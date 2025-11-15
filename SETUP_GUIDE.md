# DermaOnco-AI - Setup and Run Guide

## 📋 Prerequisites

Before running the project, ensure you have:

1. **Python 3.8 or higher** installed
2. **pip** (Python package manager)
3. **Git** (optional, for version control)
4. **Google Cloud Account** (for Text-to-Speech and Speech-to-Text)
5. **Firebase Account** (for authentication)
6. **Gemini API Key** (from Google AI Studio)

## 🚀 Quick Start Guide

### Step 1: Install Python Dependencies

Open PowerShell/Command Prompt in the project directory and run:

```bash
pip install -r requirement.txt
```

**Note**: This will install all required packages including Flask, Firebase Admin, YOLO, OpenCV, and Google Cloud APIs.

### Step 2: Set Up Google Cloud Services

#### A. Firebase Authentication Setup
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing one
3. Go to **Project Settings** → **Service Accounts**
4. Click **Generate New Private Key**
5. Save the downloaded JSON file as `serviceaccountkey.json` in the project root

#### B. Google Cloud Text-to-Speech & Speech-to-Text
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable **Cloud Text-to-Speech API** and **Cloud Speech-to-Text API**
3. Create a service account and download the JSON key
4. The JSON files should already be in your project:
   - `gen-lang-client-0204689202-80d5fc6624a6.json`
   - `gen-lang-client-0204689202-8b25698e8d18.json`

### Step 3: Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the API key for the next step

### Step 4: Create Environment Configuration

Create a `.env` file in the project root directory:

```bash
# On Windows PowerShell
New-Item -Path .env -ItemType File
```

Or manually create a file named `.env` and add:

```env
# Gemini API Key (Required)
GEMINI_API_KEY=your_gemini_api_key_here

# YOLO Model Path (Optional - defaults to "best.pt")
YOLO_MODEL_PATH=best.pt

# Google Cloud credentials path (if needed)
GOOGLE_APPLICATION_CREDENTIALS=gen-lang-client-0204689202-80d5fc6624a6.json
```

**Replace** `your_gemini_api_key_here` with your actual Gemini API key.

### Step 5: Set Up Google Cloud Credentials

Set the Google Cloud credentials environment variable:

**Windows PowerShell:**
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\DermaOnco-Ai\gen-lang-client-0204689202-80d5fc6624a6.json"
```

**Windows Command Prompt:**
```cmd
set GOOGLE_APPLICATION_CREDENTIALS=C:\DermaOnco-Ai\gen-lang-client-0204689202-80d5fc6624a6.json
```

**Note**: Replace the path with your actual project path.

### Step 6: Get YOLO Model File

You need a trained YOLO model for skin disease detection:

**Option 1**: If you have a trained model:
- Place your `best.pt` file in the project root directory

**Option 2**: If you don't have a model:
- You'll need to train a YOLO model or download a pre-trained one
- Update the `YOLO_MODEL_PATH` in the `.env` file to point to your model

### Step 7: Run the Application

```bash
python app.py
```

You should see output like:
```
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

### Step 8: Access the Application

Open your web browser and go to:
```
http://localhost:5000
```

or
```
http://127.0.0.1:5000
```

## 🎯 Application Features

Once running, you can:

1. **Sign Up / Login** - Create an account using email and password
2. **Chat Assistant** - Ask health-related questions in English, Hindi, or Marathi
3. **Image Analysis** - Upload skin lesion images for AI-powered detection
4. **PDF Report Analysis** - Upload medical reports and ask questions about them
5. **Voice Input** - Use speech-to-text for hands-free interaction

## 📁 Project Structure

```
DermaOnco-Ai/
├── app.py                          # Main Flask application
├── requirement.txt                 # Python dependencies
├── serviceaccountkey.json          # Firebase credentials (you need to add this)
├── gen-lang-client-*.json         # Google Cloud credentials (already present)
├── best.pt                         # YOLO model (you need to add this)
├── .env                            # Environment variables (create this)
├── templates/                      # HTML templates
│   ├── index.html                 # Main dashboard
│   ├── login.html                 # Login page
│   ├── signup.html                # Signup page
│   └── report.html                # PDF report analysis
├── static/                         # Static files
│   ├── uploads/                   # User uploaded images
│   ├── results/                   # Detection results
│   ├── speech/                    # Audio files
│   └── pdfs/                      # Uploaded PDFs
└── report_qa_llama/               # Alternative PDF Q&A implementation
    └── app.py
```

## ⚠️ Troubleshooting

### Issue: "YOLO model not found"
**Solution**: 
- Ensure `best.pt` file exists in the project root
- Or update `YOLO_MODEL_PATH` in `.env` to point to your model file

### Issue: "Firebase initialization error"
**Solution**:
- Verify `serviceaccountkey.json` exists in project root
- Check the JSON file is valid and not corrupted
- Ensure Firebase Admin SDK is properly installed

### Issue: "Google Cloud API error"
**Solution**:
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\DermaOnco-Ai\gen-lang-client-0204689202-80d5fc6624a6.json"
```
- Run this command before starting the app
- Or add it to your system environment variables permanently

### Issue: "Port 5000 already in use"
**Solution**:
```bash
# Change the port in app.py at the bottom:
if __name__ == "__main__":
    app.run(debug=True, port=5001)
```

### Issue: "Module not found" errors
**Solution**:
```bash
pip install --upgrade pip
pip install -r requirement.txt
```

## 🔒 Security Notes

1. **Never commit** `.env` file to version control
2. **Never commit** `serviceaccountkey.json` to version control
3. Keep your API keys secure
4. Use environment variables for sensitive data
5. For production, use a proper WSGI server (not Flask's development server)

## 📝 Optional: Running the Alternative PDF Q&A App

There's an alternative PDF Q&A implementation in `report_qa_llama/`:

```bash
cd report_qa_llama
python app.py
```

This runs on the same port (5000) by default, so stop the main app first.

## 🎓 Development Tips

### Enable Hot Reload
The app already has `debug=True`, so changes to Python files will auto-reload.

### View Console Logs
Check the terminal where you ran `python app.py` for error messages and logs.

### Test Individual Features
- Test chat: `/chat` endpoint
- Test image analysis: `/analyze` endpoint
- Test PDF upload: `/upload-pdf` endpoint

## 📞 Need Help?

If you encounter issues:
1. Check the terminal for error messages
2. Verify all configuration files are in place
3. Ensure all API keys are valid
4. Check firewall settings if you can't access localhost

---

**Ready to go!** 🚀 Follow these steps and your DermaOnco-AI application should be running smoothly.

