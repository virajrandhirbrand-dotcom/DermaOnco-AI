# 🚀 Quick Start - DermaOnco-AI

## First Time Setup (5 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirement.txt
```

### 2. Create `.env` File
Create a file named `.env` in the project root with:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
YOLO_MODEL_PATH=best.pt
```

### 3. Add Required Files
Place these files in the project root:
- ✅ `serviceaccountkey.json` - Firebase credentials (download from Firebase Console)
- ✅ `best.pt` - Your trained YOLO model for skin disease detection

### 4. Set Google Cloud Credentials (One-time)
**PowerShell:**
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="$PWD\gen-lang-client-0204689202-80d5fc6624a6.json"
```

**Command Prompt:**
```cmd
set GOOGLE_APPLICATION_CREDENTIALS=%CD%\gen-lang-client-0204689202-80d5fc6624a6.json
```

---

## Running the Application

### Option 1: Use Launcher Script (Easiest) ✨

**Windows Command Prompt:**
```cmd
run.bat
```

**Windows PowerShell:**
```powershell
.\run.ps1
```

### Option 2: Manual Run
```bash
python app.py
```

---

## Access the Application

Open your browser and go to:
```
http://localhost:5000
```

---

## What You'll See

1. **Landing Page** - Beautiful homepage with login/signup
2. **Dashboard** - After login, access to:
   - 💬 AI Chat Assistant (English, Hindi, Marathi)
   - 🖼️ Image Analysis (Upload skin lesion images)
   - 📄 PDF Report Q&A (Upload medical reports)

---

## Checklist ✓

Before running, make sure you have:
- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip install -r requirement.txt`)
- [ ] `.env` file with `GEMINI_API_KEY`
- [ ] `serviceaccountkey.json` for Firebase
- [ ] `best.pt` YOLO model file
- [ ] Google Cloud credentials set

---

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirement.txt
```

### "YOLO model not found" warning
- Place your `best.pt` file in the project root
- Or update `YOLO_MODEL_PATH` in `.env`

### "Port 5000 already in use"
- Change port in `app.py`: `app.run(debug=True, port=5001)`

### Can't access localhost:5000
- Check if Python is running (you should see Flask logs)
- Try `http://127.0.0.1:5000` instead
- Check firewall settings

---

## Need Full Documentation?

See `SETUP_GUIDE.md` for detailed setup instructions and troubleshooting.

---

**Ready in 5 minutes!** 🎉

