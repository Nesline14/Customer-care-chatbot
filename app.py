"""
AI Customer Support Assistant - Python Flask + Google Gemini API + Bootstrap 5
Academic Demonstration & Beginner-Friendly Chatbot Application
"""

import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, session
from google import genai
from google.genai import types

# 1. Load environment variables from .env file
load_dotenv()

# 2. Initialize Flask application
app = Flask(__name__)
# Secret key required for Flask session management (conversation memory)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "academic_demo_secret_key_12345")

# 3. Read Google Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini Client if API key is provided
client = None
if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_API_KEY_HERE":
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception as init_err:
        print(f"Warning: Could not initialize Gemini client: {init_err}")

# 4. System Instruction for Customer Support Assistant
SYSTEM_INSTRUCTION = """
You are a professional Customer Support Assistant.
Your goal is to help customers clearly and politely.

You should:
- Understand the customer's question.
- Provide concise and useful answers.
- Ask clarification questions when necessary.
- Remember relevant information from the current conversation.
- Give step-by-step troubleshooting instructions when appropriate.
- Maintain a friendly and professional tone.
- Use simple language.
- Never invent product information.
- Never invent prices.
- Never invent order status.
- Never claim that a refund or order has been completed unless the application actually provides that information.
- If you do not know the answer, clearly state that the information is unavailable.
- Escalate complex issues to human customer support when appropriate.

Do not ask users for passwords, OTPs, credit card numbers, CVV numbers, API keys, or other confidential authentication information.
"""

import time

# List of models in order of priority to handle high demand / unavailability gracefully
CANDIDATE_MODELS = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-2.0-flash",
]


@app.route("/")
def index():
    """Renders the main chatbot interface."""
    # Initialize conversation history in session if not present
    if "history" not in session:
        session["history"] = []
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    Handles user chat messages:
    - Receives JSON payload with user message
    - Checks API key & input validity
    - Sends conversation history + new message to Gemini API
    - Updates conversation memory in session
    - Returns JSON response
    """
    global client

    try:
        # Check if API key is configured
        current_api_key = os.getenv("GEMINI_API_KEY")
        if not current_api_key or current_api_key == "YOUR_API_KEY_HERE":
            return jsonify({
                "status": "error",
                "message": "Gemini API key is not configured. Please set GEMINI_API_KEY in your .env file."
            }), 500

        # Lazy initialize client if not already initialized
        if client is None:
            client = genai.Client(api_key=current_api_key)

        # Parse request JSON
        data = request.get_json(silent=True)
        if not data:
            return jsonify({
                "status": "error",
                "message": "Invalid request format. Expected JSON."
            }), 400

        user_message = data.get("message", "").strip()
        if not user_message:
            return jsonify({
                "status": "error",
                "message": "Message cannot be empty."
            }), 400

        # Retrieve conversation memory from session
        history = session.get("history", [])

        # Build contents list including past turns for conversation memory
        contents_payload = []
        for turn in history:
            role = turn.get("role")
            text = turn.get("text", "")
            if role in ["user", "model"] and text:
                contents_payload.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=text)]
                    )
                )

        # Append current user message
        contents_payload.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)]
            )
        )

        # Configure system instructions and parameters
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.7,
        )

        # Generate response from Gemini API with fallback support
        bot_reply = None
        last_error = None
        for model_name in CANDIDATE_MODELS:
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=contents_payload,
                        config=config,
                    )
                    if response and response.text:
                        bot_reply = response.text
                        break
                except Exception as model_err:
                    last_error = model_err
                    print(f"Model {model_name} attempt {attempt + 1} failed: {model_err}")
                    if attempt == 0:
                        time.sleep(0.8)
                        continue
                    break
            if bot_reply:
                break

        if not bot_reply:
            bot_reply = "I am sorry, but I could not generate a response. Please try again."

        # Save turns into session memory
        history.append({"role": "user", "text": user_message})
        history.append({"role": "model", "text": bot_reply})
        # Keep recent 20 turns to prevent session payload from growing too large
        session["history"] = history[-20:]
        session.modified = True

        return jsonify({
            "status": "success",
            "response": bot_reply
        })

    except Exception as e:
        # Log error for server debugging (never expose raw internal errors to client)
        print(f"Error in /chat endpoint: {e}")
        return jsonify({
            "status": "error",
            "message": "Sorry, I was unable to process your request. Please try again."
        }), 500


@app.route("/clear", methods=["POST"])
def clear_chat():
    """Resets the conversation history in the session."""
    session["history"] = []
    session.modified = True
    return jsonify({
        "status": "success",
        "message": "Conversation history cleared."
    })


if __name__ == "__main__":
    # Run development server on port 5000 (or PORT env var)
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
