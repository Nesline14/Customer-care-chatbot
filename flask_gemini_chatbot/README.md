# AI Customer Support Assistant (Flask + Google Gemini API + Bootstrap 5)

A clean, beginner-friendly, and responsive AI chatbot web application built with **Python Flask**, **Google Gemini API**, and **Bootstrap 5**. Designed specifically for academic demonstrations, classroom walkthroughs, and student projects.

---

## 1. Project Overview

This project demonstrates how to connect a modern Large Language Model (**Google Gemini**) to a **Python Flask** web backend and present it to users with a responsive **Bootstrap 5** frontend interface.

The chatbot is configured as a **Customer Support Assistant** capable of answering product queries, handling returns and refund inquiries, helping with troubleshooting, and maintaining multi-turn conversational memory within a user's session.

---

## 2. Features

- **Google Gemini Integration**: Uses Google's official Gemini API to generate fast, helpful responses.
- **Customer Support Persona**: Pre-configured system instructions adhering to polite, accurate, and safe customer service guidelines.
- **Conversational Memory**: Retains multi-turn chat history during the user's active session.
- **Bootstrap 5 UI**: Clean, modern, responsive card layout with message bubbles, quick suggestions, and live typing indicators.
- **Robust Error Handling**: Graceful error handling for missing API keys, empty inputs, network timeouts, and API exceptions.
- **Zero Heavy Frontend Frameworks**: Pure HTML5, Jinja2 templates, Bootstrap 5 CDN, and standard browser JavaScript (Fetch API).

---

## 3. Technologies Used

- **Python 3.10+**
- **Flask** (Lightweight WSGI web application framework)
- **google-genai** (Official Google GenAI SDK for Gemini models)
- **python-dotenv** (Loads environment variables from `.env`)
- **Jinja2** (Flask HTML templating engine)
- **Bootstrap 5.3 & Bootstrap Icons** (Loaded via official CDN)

---

## 4. Project Structure

```text
flask_gemini_chatbot/
│
├── app.py              # Main Flask application and Gemini API route handlers
├── requirements.txt    # Python dependencies list
├── .env                # Local environment variables (GEMINI_API_KEY)
├── .gitignore          # Files excluded from version control
├── README.md           # Documentation and setup guide
│
└── templates/
    └── index.html      # Bootstrap 5 Jinja2 chat template
```

---

## 5. Google AI Studio API Key Setup

1. Visit [Google AI Studio](https://aistudio.google.com/).
2. Sign in with your Google account.
3. Click **"Get API key"** and create a new API key.
4. Open the `.env` file in the project root.
5. Replace `YOUR_API_KEY_HERE` with your actual API key:

```env
GEMINI_API_KEY=AIzaSy...YourActualKeyHere
```

> **Security Note:** Never commit your `.env` file or hardcode your API key inside `app.py`. The `.gitignore` file is already set up to exclude `.env` from Git commits.

---

## 6. Installation & Setup Instructions

### Step 1: Clone or Open the Project
Open a terminal in the project directory (`flask_gemini_chatbot` or project root).

### Step 2: Create a Virtual Environment

**Windows:**
```bash
python -m venv venv
```

**macOS / Linux:**
```bash
python3 -m venv venv
```

### Step 3: Activate the Virtual Environment

**Windows (Command Prompt / PowerShell):**
```bash
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure `.env`
Ensure your `.env` file exists with your `GEMINI_API_KEY`:
```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
```

---

## 7. Running the Application

Start the Flask development server:

```bash
python app.py
```

Open your browser and navigate to:
```text
http://127.0.0.1:5000/
```

---

## 8. Customizing the Chatbot Persona

You can change the assistant's behavior, tone, and scope by editing the `SYSTEM_INSTRUCTION` variable in `app.py`:

```python
SYSTEM_INSTRUCTION = """
You are a friendly IT Helpdesk Assistant.
Help users troubleshoot computer hardware, software installations, and network issues.
Provide clear step-by-step instructions.
"""
```

You can also change the model in `app.py` (e.g., `gemini-2.5-flash` or `gemini-3.7-flash`):
```python
MODEL_NAME = "gemini-2.5-flash"
```

---

## 9. Security & Academic Best Practices

1. **Environment Variables**: Always store sensitive credentials such as `GEMINI_API_KEY` in `.env` and load them using `python-dotenv`.
2. **Input Validation**: The `/chat` endpoint verifies that user messages are non-empty strings before dispatching requests to Gemini.
3. **Session Secret**: Set a unique `FLASK_SECRET_KEY` in production to sign session cookies securely.
4. **XSS Protection**: HTML entities are sanitized before rendering message bubbles in the browser.
