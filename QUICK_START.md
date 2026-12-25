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
# Firebase Web API key (Required for login)
# Firebase Console > Project settings > General > Web API Key
FIREBASE_WEB_API_KEY=your_firebase_web_api_key
YOLO_MODEL_PATH=best.pt
```

### 3. Add Required Files
Place these files in the project root:
- ✅ `best.pt` - Your trained YOLO model for skin disease detection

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
http://127.0.0.1:5001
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
- [ ] Python 3.10+ installed
- [ ] All dependencies installed (`pip install -r requirement.txt`)
- [ ] `.env` file with `GEMINI_API_KEY`
- [ ] `FIREBASE_WEB_API_KEY` in `.env` for login
- [ ] `best.pt` YOLO model file (only for skin photo checks)

---

## Troubleshooting

### "Module not found" error
```bash
pip install -r requirement.txt
```

### "YOLO model not found" warning
- Place your `best.pt` file in the project root
- Or update `YOLO_MODEL_PATH` in `.env`

### "Port already in use"
- Change `PORT` in `.env`

### Can't access 127.0.0.1:5001
- Check if Python is running (you should see Flask logs)
- Check firewall settings

---

## Need Full Documentation?

See `SETUP_GUIDE.md` for detailed setup instructions and troubleshooting.

---

**Ready in 5 minutes!** 🎉

