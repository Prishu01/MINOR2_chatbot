import os
import sys
import logging
from flask import Flask, request, jsonify, render_template

# Reconfigure stdout/stderr for Windows UTF-8 encoding compatibility
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("app")

app = Flask(__name__)

# Global chatbot instance
chatbot = None

def get_chatbot():
    global chatbot
    if chatbot is None:
        logger.info("Initializing SISTecChatbot (lazy-load)...")
        from chatbot_main import SISTecChatbot
        # Disable server-side voice output as Render runs in headless mode
        chatbot = SISTecChatbot(enable_voice=False)
        logger.info("SISTecChatbot successfully initialized!")
    return chatbot

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"answer": "Please provide a valid question."}), 400
    
    try:
        bot = get_chatbot()
        answer = bot.answer_question(question)
        return jsonify({"answer": answer})
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return jsonify({"answer": f"An error occurred on the server: {str(e)}"}), 500

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    # Get port from environment variable for Render deployment
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
