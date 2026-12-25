from flask import Flask, request, render_template, jsonify, redirect, session
from werkzeug.utils import secure_filename
import os
import time
import pdfplumber
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from flask_babel import Babel
from functools import lru_cache, wraps
import re
import uuid
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)  # the relative paths below work from any launch folder

# Load environment variables
load_dotenv(os.path.join(BASE_DIR, ".env"))

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
FIREBASE_WEB_API_KEY = os.getenv("FIREBASE_WEB_API_KEY", "")

# Flask app setup
app = Flask(__name__)
# A fixed key keeps users logged in when the server restarts
app.secret_key = os.getenv("FLASK_SECRET_KEY") or os.urandom(24)
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.getenv("VERCEL")))

UPLOAD_FOLDER = "static/uploads"
RESULT_FOLDER = "static/results"

# Babel for multilingual
babel = Babel(app)
LANGUAGES = ['en', 'hi', 'mr']
babel.init_app(app, locale_selector=lambda: request.accept_languages.best_match(LANGUAGES))

# Load YOLOv8 model
# Make sure to place your model file in the project root or update this path
model_path = os.getenv("YOLO_MODEL_PATH", "best.pt")
if not os.path.exists(model_path):
    print(f"Warning: YOLO model not found at {model_path}. Please update the path.")
    model = None
else:
    # Imported only when needed: these packages are too large for Vercel
    from ultralytics import YOLO
    for folder in [UPLOAD_FOLDER, RESULT_FOLDER]:
        os.makedirs(folder, exist_ok=True)
    model = YOLO(model_path)

@lru_cache(maxsize=None)
def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Chat is not set up yet: GEMINI_API_KEY is missing.")
    return genai.Client(api_key=api_key, http_options={"timeout": 60_000})

def ask_gemini(prompt):
    client = get_gemini_client()
    for wait in (1, 3, None):  # Gemini is sometimes overloaded for a moment
        try:
            response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            break
        except genai_errors.APIError as e:
            print(f"Gemini error {e.code}: {e.message}")
            if e.code == 429:
                raise RuntimeError("The AI has reached its usage limit. Please try again later.")
            if e.code not in (500, 503):
                raise RuntimeError("The AI could not answer. Please try again later.")
            if wait is None:
                raise RuntimeError("The AI is busy right now. Please try again in a minute.")
            time.sleep(wait)
    if not response.text:
        raise RuntimeError("Gemini returned an empty answer.")
    # The page shows plain text, so turn Markdown into something readable
    text = re.sub(r"^\s*[*-]\s+", "• ", response.text, flags=re.M)
    text = re.sub(r"^#+\s*", "", text, flags=re.M)
    return re.sub(r"\*{1,3}(\S(?:.*?\S)?)\*{1,3}", r"\1", text).strip()

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

def unique_filename(original, extension):
    # secure_filename() returns "" for names such as "रिपोर्ट.pdf"
    stem = os.path.splitext(secure_filename(original))[0] or "file"
    return f"{stem[:60]}_{uuid.uuid4().hex[:8]}{extension}"

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if 'user' not in session:
            if request.method == "GET":
                return redirect('/login')
            return jsonify({"error": "Please log in first."}), 401
        return view(*args, **kwargs)
    return wrapped

FIREBASE_ERRORS = {
    "INVALID_LOGIN_CREDENTIALS": "Incorrect email or password.",
    "INVALID_PASSWORD": "Incorrect email or password.",
    "EMAIL_NOT_FOUND": "Incorrect email or password.",
    "INVALID_EMAIL": "Please enter a valid email address.",
    "EMAIL_EXISTS": "An account with this email already exists.",
    "WEAK_PASSWORD": "Password must be at least 6 characters.",
    "USER_DISABLED": "This account has been disabled.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many attempts. Please try again later.",
}

def firebase_auth(action, **fields):
    """Call Firebase Authentication and return the account's email address."""
    if not FIREBASE_WEB_API_KEY:
        raise RuntimeError("Login is not configured: FIREBASE_WEB_API_KEY is missing "
                           "(Firebase Console > Project settings > General > Web API Key).")
    try:
        response = requests.post(
            f"https://identitytoolkit.googleapis.com/v1/accounts:{action}",
            params={"key": FIREBASE_WEB_API_KEY},
            json=fields,
            timeout=15,
        )
    except requests.RequestException:
        # The original error text contains the request URL, so don't show it
        raise RuntimeError("Could not reach Firebase. Check your internet connection.") from None
    data = response.json()
    if response.ok:
        return data["email"]
    # Codes can carry details, e.g. "WEAK_PASSWORD : Password should be ..."
    code = data.get("error", {}).get("message", "").split(" ")[0]
    raise RuntimeError(FIREBASE_ERRORS.get(code, f"Firebase error: {code or response.status_code}"))

def verify_password(email, password):
    return firebase_auth("signInWithPassword", email=email, password=password, returnSecureToken=True)

def create_account(email, password):
    return firebase_auth("signUp", email=email, password=password, returnSecureToken=True)

def send_password_reset(email):
    try:
        firebase_auth("sendOobCode", requestType="PASSWORD_RESET", email=email)
    except RuntimeError as e:
        # Don't reveal whether an account exists for this address
        if str(e) != FIREBASE_ERRORS["EMAIL_NOT_FOUND"]:
            raise

# ------------------ ROUTES ------------------ #

@app.context_processor
def template_globals():
    return {"model_ready": model is not None}

@app.route('/')
def index():
    if 'user' in session:
        return render_template("index.html", user=session['user'])
    return render_template("landing.html")

@app.route('/home')
def home():
    # The landing page, also reachable while logged in
    return render_template("landing.html")

@app.route('/forgot-password', methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        try:
            send_password_reset(request.form["email"])
            return render_template("forgot.html", sent=True)
        except Exception as e:
            return render_template("forgot.html", error=str(e))
    return render_template("forgot.html")

@app.route('/signup', methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        try:
            email = request.form["email"]
            password = request.form["password"]
            create_account(email, password)
            return redirect("/login?created=1")
        except Exception as e:
            return render_template("signup.html", error=str(e))
    return render_template("signup.html")

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            email = request.form["email"]
            password = request.form["password"]
            session['user'] = verify_password(email, password)
            return redirect('/')
        except Exception as e:
            return render_template("login.html", error=str(e))
    return render_template("login.html")

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

@app.route('/report')
@login_required
def report():
    return render_template("report.html")

@app.route("/chat", methods=["POST"])
@login_required
def chat():
    try:
        data = request.json
        message = data.get("message", "")
        lang = data.get("lang", "en")
        prompts = {
            "en": "Answer concisely in English:",
            "hi": "सवाल का उत्तर सरल हिंदी में दें:",
            "mr": "प्रश्नाचे उत्तर सोप्या मराठीत द्या:"
        }
        prompt = prompts.get(lang, prompts["en"])
        return jsonify({"reply": ask_gemini(f"{prompt}\n{message}")})
    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"})

@app.route("/analyze", methods=["POST"])
@login_required
def analyze():
    try:
        if model is None:
            return jsonify({"error": "YOLO model not loaded. Please configure the model path."}), 500
            
        file = request.files.get("image")
        if not file or file.filename == "":
            return jsonify({"error": "No image uploaded."}), 400

        extension = os.path.splitext(file.filename)[1].lower()
        if extension not in IMAGE_EXTENSIONS:
            return jsonify({"error": "Please upload a JPG, PNG, WEBP or BMP image."}), 400
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename(file.filename, extension))
        file.save(filepath)

        # Run YOLO detection with confidence threshold 0.5, suppress verbose output
        results = model.predict(filepath, conf=0.5, verbose=False)

        if not results or len(results) == 0:
            return jsonify({"error": "No results from model."}), 200

        result = results[0]  # first prediction result

        # Check if boxes are detected
        if not hasattr(result, 'boxes') or len(result.boxes) == 0:
            return jsonify({"error": "No detections made."}), 200

        detected = {}
        class_names = model.names

        # Extract detected boxes info: class and confidence
        for box in result.boxes:
            cls_id = int(box.cls.item())
            conf = float(box.conf.item())
            name = class_names.get(cls_id, f"class_{cls_id}")
            # Store max confidence per class
            if name not in detected or conf > detected[name]:
                detected[name] = conf

        # Annotate image with bounding boxes
        annotated_bgr = result.plot()  # already BGR, which is what cv2.imwrite expects

        # Save annotated image to results folder
        result_name = f"result_{int(time.time())}_{uuid.uuid4().hex[:8]}.jpg"
        result_path = os.path.join(RESULT_FOLDER, result_name)
        import cv2
        cv2.imwrite(result_path, annotated_bgr)

        detected_list = [f"{name} ({conf:.0%})" for name, conf in detected.items()]
        if not detected_list:
            detected_list = ["No specific conditions detected"]

        return jsonify({
            "result_url": f"/static/results/{result_name}",
            "detected_conditions": detected_list
        })

    except Exception as e:
        return jsonify({"error": f"Image analysis error: {str(e)}"}), 500

@app.route('/upload-pdf', methods=['POST'])
@login_required
def upload_file():
    try:
        file = request.files.get('pdf')
        if not file or not file.filename.lower().endswith(".pdf"):
            return jsonify({"error": "Please choose a PDF file."}), 400
        # Read from memory and never saved. The browser keeps the text and sends
        # it with each question.
        with pdfplumber.open(file.stream) as pdf:
            text = "\n".join([page.extract_text() or '' for page in pdf.pages])
        if not text.strip():
            return jsonify({"error": "No readable text in this PDF (it may be a scan)."}), 400
        return jsonify({"message": "PDF uploaded and processed.", "text": text})
    except Exception as e:
        return jsonify({"error": f"Could not read the PDF: {e}"}), 400

@app.route('/ask', methods=['POST'])
@login_required
def ask():
    try:
        question = request.json.get("question")
        pdf_text = request.json.get("document")
        if not pdf_text:
            return jsonify({"error": "Please upload a PDF first."}), 400
        prompt = f"Based on this document, answer the question:\nDOCUMENT:\n{pdf_text}\n\nQUESTION:\n{question}"
        return jsonify({"answer": ask_gemini(prompt)})
    except Exception as e:
        return jsonify({"error": str(e)}), 502

if __name__ == "__main__":
    app.run(debug=True, port=int(os.getenv("PORT", "5001")))
