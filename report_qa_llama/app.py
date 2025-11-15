import os
import pdfplumber
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

load_dotenv()  # Load from .env
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

pdf_text = ""  # global variable to store PDF text

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/upload', methods=['POST'])
def upload_file():
    global pdf_text
    file = request.files['pdf']
    if file:
        path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(path)

        # Extract text from PDF
        with pdfplumber.open(path) as pdf:
            pdf_text = "\n".join([page.extract_text() or '' for page in pdf.pages])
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

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)

    return jsonify({"answer": response.text.strip()})

if __name__ == "__main__":
    app.run(debug=True)
