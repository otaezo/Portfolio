"""
Marla Flask API - Backend for conversational AI with dual-format logging.

This is the central API that:
- Routes messages to the appropriate conversation engine (Claude or OpenAI)
- Manages conversation sessions
- Logs everything in dual format (markdown + CSV)
- Returns responses to the frontend

Model switching happens in config.py - change ACTIVE_MODEL to switch between Claude and GPT.
"""

import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS

import config
from claude_engine import ClaudeEngine
from openai_engine import OpenAIEngine
from logger import ConversationLogger


app = Flask(__name__)
CORS(app)  # Allow frontend to connect from different origin

# Initialize logger
logger = ConversationLogger(log_dir="../logs")

# Store active conversation sessions in memory
# In production, this would be a database
# Format: {session_id: {"history": [...], "turn": 1, "engine": ...}}
sessions = {}


def get_conversation_engine():
    """
    Get the appropriate conversation engine based on config.

    Returns:
        ConversationEngine instance (Claude or OpenAI)
    """
    active_config = config.get_active_config()
    model_name = config.get_active_model_name()

    if model_name == "claude":
        return ClaudeEngine(
            api_key=active_config["api_key"],
            model=active_config["model"],
            max_tokens=active_config["max_tokens"]
        )
    elif model_name == "openai":
        return OpenAIEngine(
            api_key=active_config["api_key"],
            model=active_config["model"],
            max_tokens=active_config["max_tokens"]
        )
    else:
        raise ValueError(f"Unknown model: {model_name}")


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "active_model": config.get_active_model_name()
    })


@app.route('/api/session/start', methods=['POST'])
def start_session():
    """
    Start a new conversation session.

    Request body (optional):
        {
            "user_name": "Allison"  # Defaults to "User" if not provided
        }

    Returns:
        {
            "session_id": "unique-session-id",
            "model": "claude" or "openai"
        }
    """
    data = request.get_json() or {}
    user_name = data.get('user_name', 'User')

    # Generate unique session ID
    session_id = str(uuid.uuid4())

    # Initialize session
    sessions[session_id] = {
        "history": [],
        "turn": 1,
        "user_name": user_name
    }

    # Start logging
    logger.start_conversation(session_id, user_name)

    return jsonify({
        "session_id": session_id,
        "model": config.get_active_model_name()
    })


@app.route('/api/session/message', methods=['POST'])
def send_message():
    """
    Send a message and get a response.

    Request body:
        {
            "session_id": "session-id",
            "message": "How do I access the lake?"
        }

    Returns:
        {
            "response": "Assistant's response...",
            "metadata": {
                "model": "claude-3-5-sonnet-20241022",
                "tokens_in": 45,
                "tokens_out": 234,
                "latency_ms": 1200,
                "turn": 1
            }
        }
    """
    data = request.get_json()

    if not data or 'session_id' not in data or 'message' not in data:
        return jsonify({"error": "Missing session_id or message"}), 400

    session_id = data['session_id']
    user_message = data['message']

    # Check if session exists
    if session_id not in sessions:
        return jsonify({"error": "Invalid session_id"}), 404

    session = sessions[session_id]

    try:
        # Get conversation engine
        engine = get_conversation_engine()

        # Send message to engine
        response_text, metadata = engine.send_message(
            user_message,
            session["history"]
        )

        # Update session history
        session["history"].append({"role": "user", "content": user_message})
        session["history"].append({"role": "assistant", "content": response_text})

        # Log the turn
        logger.log_turn(
            conversation_id=session_id,
            turn=session["turn"],
            user_message=user_message,
            assistant_message=response_text,
            metadata=metadata
        )

        # Increment turn counter
        current_turn = session["turn"]
        session["turn"] += 1

        # Add turn number to metadata
        metadata["turn"] = current_turn

        return jsonify({
            "response": response_text,
            "metadata": metadata
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/session/end', methods=['POST'])
def end_session():
    """
    End a conversation session.

    Request body:
        {
            "session_id": "session-id"
        }

    Returns:
        {
            "status": "ended"
        }
    """
    data = request.get_json()

    if not data or 'session_id' not in data:
        return jsonify({"error": "Missing session_id"}), 400

    session_id = data['session_id']

    if session_id not in sessions:
        return jsonify({"error": "Invalid session_id"}), 404

    # Mark conversation as ended in logs
    logger.end_conversation(session_id)

    # Clean up session
    del sessions[session_id]

    return jsonify({"status": "ended"})


if __name__ == '__main__':
    # Run Flask app
    # In production, use a proper WSGI server like gunicorn
    app.run(debug=True, host='0.0.0.0', port=5000)
