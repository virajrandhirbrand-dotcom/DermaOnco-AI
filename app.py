from flask import Flask, request, render_template, jsonify, redirect, session
from werkzeug.utils import secure_filename
import firebase_admin
from firebase_admin import credentials, auth
from ultralytics import YOLO
import os
import time
import cv2
import pdfplumber
from PIL import Image
from dotenv import load_dotenv
import google.generativeai as genai
from google.cloud import texttospeech, speech
from flask_babel import Babel

# Load environment variables
load_dotenv()

# Initialize Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Firebase Admin Init
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceaccountkey.json")
    firebase_admin.initialize_app(cred)

# Flask app setup
app = Flask(__name__)
app.secret_key = os.urandom(24)

# Create directories if they don't exist
UPLOAD_FOLDER = "static/uploads"
SPEECH_FOLDER = "static/speech"
RESULT_FOLDER = "static/results"
PDF_FOLDER = "static/pdfs"
for folder in [UPLOAD_FOLDER, SPEECH_FOLDER, RESULT_FOLDER, PDF_FOLDER]:
    os.makedirs(folder, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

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
    model = YOLO(model_path)

# Google Cloud clients
tts_client = texttospeech.TextToSpeechClient()
speech_client = speech.SpeechClient()

# Global variable for PDF text
pdf_text = ""

# ------------------ ROUTES ------------------ #

@app.route('/')
def index():
    if 'user' in session:
        return render_template("index.html", user=session['user'])
    return redirect('/login')

@app.route('/signup', methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        try:
            email = request.form["email"]
            password = request.form["password"]
            auth.create_user(email=email, password=password)
            return redirect("/login")
        except Exception as e:
            return render_template("signup.html", error=str(e))
    return render_template("signup.html")

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            email = request.form["email"]
            password = request.form["password"]
            user = auth.get_user_by_email(email)
            session['user'] = user.email
            return redirect('/')
        except Exception as e:
            return render_template("login.html", error=str(e))
    return render_template("login.html")

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

@app.route("/chat", methods=["POST"])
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
        gemini_model = genai.GenerativeModel(model_name="gemini-1.5-flash")
        response = gemini_model.generate_content([f"{prompt}\n{message}"])
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"})

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        if model is None:
            return jsonify({"error": "YOLO model not loaded. Please configure the model path."}), 500
            
        file = request.files.get("image")
        if not file or file.filename == "":
            return jsonify({"error": "No image uploaded."}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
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
        annotated_img = result.plot()  # numpy RGB image
        annotated_bgr = cv2.cvtColor(annotated_img, cv2.COLOR_RGB2BGR)  # convert to BGR for cv2.imwrite

        # Save annotated image to results folder
        result_name = f"result_{int(time.time())}.jpg"
        result_path = os.path.join(RESULT_FOLDER, result_name)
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

@app.route("/speak", methods=["POST"])
def speak():
    try:
        data = request.json
        text = data["text"]
        voice = data.get("voice", "en-IN-Standard-E")
        lang_code = "-".join(voice.split("-")[:2])
        synthesis_input = texttospeech.SynthesisInput(text=text)
        voice_config = texttospeech.VoiceSelectionParams(language_code=lang_code, name=voice)
        audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
        response = tts_client.synthesize_speech(input=synthesis_input, voice=voice_config, audio_config=audio_config)
        filename = f"speech_{int(time.time())}.mp3"
        filepath = os.path.join(SPEECH_FOLDER, filename)
        with open(filepath, "wb") as f:
            f.write(response.audio_content)
        return jsonify({"audio_url": f"/static/speech/{filename}"})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/speech-to-text", methods=["POST"])
def speech_to_text():
    try:
        file = request.files.get("audio")
        language = request.form.get("language", "en-IN")
        path = os.path.join(SPEECH_FOLDER, secure_filename(file.filename))
        file.save(path)
        with open(path, "rb") as f:
            content = f.read()
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000,
            language_code=language
        )
        response = speech_client.recognize(config=config, audio=speech.RecognitionAudio(content=content))
        text = response.results[0].alternatives[0].transcript if response.results else "No speech recognized."
        return jsonify({"text": text})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/upload-pdf', methods=['POST'])
def upload_file():
    global pdf_text
    file = request.files.get('pdf')
    if file:
        path = os.path.join(PDF_FOLDER, secure_filename(file.filename))
        file.save(path)
        with pdfplumber.open(path) as pdf:
            pdf_text = "\n".join([page.extract_text() or '' for page in pdf.pages])
        return jsonify({"message": "PDF uploaded and processed."})
    return jsonify({"error": "Upload failed."})

@app.route('/ask', methods=['POST'])
def ask():
    global pdf_text
    question = request.json.get("question")
    prompt = f"Based on this document, answer the question:\nDOCUMENT:\n{pdf_text}\n\nQUESTION:\n{question}"
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return jsonify({"answer": response.text.strip()})

if __name__ == "__main__":
    app.run(debug=True)
