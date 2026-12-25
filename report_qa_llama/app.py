import os
import pdfplumber
from google import genai
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# This app has no templates of its own; it shares the main app's report page and styles
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "..", "templates"),
            static_folder=os.path.join(BASE_DIR, "..", "static"))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

pdf_text = ""  # global variable to store PDF text

@app.route('/')
def index():
    return render_template("report.html")

@app.route('/upload', methods=['POST'])
@app.route('/upload-pdf', methods=['POST'])  # the path report.html posts to
def upload_file():
    global pdf_text
    file = request.files.get('pdf')
    if file:
        path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(file.filename) or "report.pdf")
        file.save(path)

        # Extract text from PDF
        try:
            with pdfplumber.open(path) as pdf:
                pdf_text = "\n".join([page.extract_text() or '' for page in pdf.pages])
        except Exception as e:
            pdf_text = ""
            return jsonify({"error": f"Could not read the PDF: {e}"}), 400
        return jsonify({"message": "PDF uploaded and processed."})
    return jsonify({"error": "Upload failed."})

@app.route('/ask', methods=['POST'])
def ask():
    global pdf_text
    question = request.json.get("question")

    prompt = f"""
    Based on the following document, answer the question:
    DOCUMENT:
    {pdf_text}

    QUESTION:
    {question}
    """

    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"), http_options={"timeout": 60_000})
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        return jsonify({"answer": (response.text or "").strip()})
    except Exception as e:
        return jsonify({"error": str(e)}), 502

if __name__ == "__main__":
    app.run(debug=True, port=int(os.getenv("PORT", "5000")))
