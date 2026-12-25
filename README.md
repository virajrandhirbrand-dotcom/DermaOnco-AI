<div align="center">

<img src="static/logo.svg" alt="" width="64">

# DermaOnco-AI

**Clear answers about your skin and your medical reports.**

Ask a question or upload a report and get a plain-language explanation in English, Hindi or Marathi.

[![Live demo](https://img.shields.io/badge/live_demo-dermaonco--ai.vercel.app-0b655e)](https://dermaonco-ai.vercel.app)
![Python](https://img.shields.io/badge/Python-3.10+-3776ab?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-AI-8e75b2?logo=googlegemini&logoColor=white)
![Firebase](https://img.shields.io/badge/Firebase-login-dd2c00?logo=firebase&logoColor=white)
![YOLO](https://img.shields.io/badge/Ultralytics_YOLO-optional-111f68)

[**Open the live demo**](https://dermaonco-ai.vercel.app) · [Run it yourself](#quick-start) · [How it works](#how-it-works) · [Limits](#limits)

<img src="docs/images/home.jpg" alt="DermaOnco-AI home page with a sample question about when to get a mole checked" width="900">

</div>

> [!IMPORTANT]
> DermaOnco-AI gives general information, not a diagnosis. See a doctor about any skin change that worries you.

## Why DermaOnco-AI

Medical reports and skin problems are hard to understand without medical training, and most explanations are only in English. DermaOnco-AI explains them in simple words, in three languages, so you can see your doctor knowing what to ask.

## Features

- **Health chat.** Ask about skin conditions, symptoms and care, and get a short answer.
- **Report questions.** Upload a PDF and ask what it means. The file is read and never saved.
- **Three languages, by text or voice.** Speak a question and listen to the answer in English, Hindi or Marathi.
- **Skin photo check (needs a model).** Marks the skin conditions a YOLO model finds in a photo. The model is [not included](#add-the-skin-photo-model).
- **Melanoma warning signs.** The home page explains the ABCDE signs doctors look for.
- **Accounts.** Sign-up, login and password reset with Firebase.
- **Phone friendly.** Works on phones and computers, with an optional dark mode.

## Screenshots

| Chat | Report questions |
|:---:|:---:|
| <img src="docs/images/chat.jpg" alt="The chat listing the warning signs of melanoma" width="430"> | <img src="docs/images/report.jpg" alt="A PDF about skin cancer explained in three points" width="430"> |

<div align="center">
<img src="docs/images/login.jpg" alt="Login page with a summary of what the app does" width="800">
</div>

## Quick start

You need Python 3.10 or newer, a free [Gemini API key](https://aistudio.google.com/apikey) and a free [Firebase project](https://console.firebase.google.com).

**1. Get the code and install it**

```bash
git clone https://github.com/Viraj0027/DermaOnco-AI.git
cd DermaOnco-AI
python -m pip install -r requirements.txt
```

**2. Turn on login in Firebase**

1. Under Authentication, Sign-in method, turn on Email/Password.
2. Under Project settings, General, copy the Web API Key.

**3. Add your keys**

Copy `.env.example` to a new file named `.env` and fill it in:

```ini
GEMINI_API_KEY=your-gemini-key
FIREBASE_WEB_API_KEY=your-firebase-web-api-key
FLASK_SECRET_KEY=a-long-random-text
```

**4. Start it**

```bash
python app.py
```

Open <http://127.0.0.1:5001>. On Windows you can also double-click `run.bat`.

## Settings

All settings go in `.env`. Never commit or share this file.

| Name | Needed | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | For AI | Chat and report questions |
| `FIREBASE_WEB_API_KEY` | For login | Sign-up, login and password reset |
| `FLASK_SECRET_KEY` | Recommended | Keeps people logged in after a restart. Required on Vercel |
| `GEMINI_MODEL` | No | `gemini-3.5-flash-lite` by default |
| `YOLO_MODEL_PATH` | No | Your skin photo model, `best.pt` by default |
| `PORT` | No | `5001` by default |

## How it works

```mermaid
flowchart LR
    A[Browser<br>text, voice, PDF, photo] --> B[Flask app]
    B --> C[Firebase<br>login and password reset]
    B --> D[Google Gemini<br>chat and report answers]
    B --> E[pdfplumber<br>text from the PDF]
    B -.->|optional| F[YOLO model<br>skin photos]
```

1. **Login.** The server checks the email and password with Firebase. Passwords are not stored in this app.
2. **Chat.** The question goes to Gemini with an instruction to answer in the chosen language.
3. **Reports.** The server takes the text out of the PDF and discards the file. The browser keeps the text and sends it with each question.
4. **Voice.** Speech recognition and reading aloud are done by the browser.

The Gemini key stays on the server and is never sent to the browser.

## Add the skin photo model

Without a model, the Skin photo page says "Coming soon" and everything else works. To turn it on:

1. Save a trained Ultralytics YOLO model as `best.pt` in the project folder.
2. Install the extra packages and restart the app:

   ```bash
   python -m pip install -r requirement.txt
   ```

<details>
<summary><b>Deploy to Vercel</b></summary>

You need [Node.js](https://nodejs.org) and a Vercel account.

```bash
npx vercel login
python build_vercel.py
npx vercel link --cwd deploy
python publish.py --keys
```

`build_vercel.py` copies only the files the website needs into `deploy/`. `--keys` saves the three keys from `.env` as secrets on Vercel. Leave it out for later updates.

The skin photo packages are too large for this setup, so that page stays off on Vercel.

</details>

<details>
<summary><b>Project structure</b></summary>

| File | What it does |
|---|---|
| `app.py` | Flask app: pages, login, chat, reports and photos |
| `templates/` | Pages |
| `static/css/site.css` | Styles |
| `static/js/app.js` | Chat, voice, uploads and language switching |
| `requirements.txt` | Packages for the website |
| `requirement.txt` | The same, plus the packages for skin photos |
| `build_vercel.py`, `publish.py` | Prepare and publish the Vercel site |
| `run.bat`, `run.ps1` | Start the app on Windows |
| `report_qa_llama/` | Separate, smaller report app without login, on port 5002 |

</details>

<details>
<summary><b>Pages and API routes</b></summary>

| Page | Address |
|---|---|
| Home | `/home` |
| Dashboard (home page when logged out) | `/` |
| Log in | `/login` |
| Create account | `/signup` |
| Reset password | `/forgot-password` |
| Report questions only | `/report` |

| Method | Route | Purpose |
|---|---|---|
| `POST` | `/chat` | Ask a health question |
| `POST` | `/upload-pdf` | Get the text of a PDF |
| `POST` | `/ask` | Ask about that text |
| `POST` | `/analyze` | Check a JPG, PNG, WEBP or BMP skin photo |

These routes need a login.

</details>

## Limits

- AI answers can be wrong. Check anything important with a doctor.
- A photo check can't rule out skin cancer.
- Questions and report text are sent to Google Gemini. Remove names and other private details first.
- Scanned PDFs without selectable text can't be read.
- The live demo accepts PDFs up to about 4 MB.
- Voice input depends on the browser. Chrome and Edge support it.
- Skin photos checked on your own computer are saved in `static/uploads` and `static/results`. Clear these folders before hosting the app for others.
- The live demo may differ slightly from the code in this repository.
