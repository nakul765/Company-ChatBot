import secrets
from pathlib import Path

from flask import (
    Flask,
    jsonify,
    request,
    send_from_directory,
    session
)

from auth.authentication import Authentication
from auth.permissions import Permissions
from llm.rag_llm import RAGLLM


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = Flask(__name__, static_folder=None)

app.secret_key = secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)


# ==========================================
# SERVICES
# ==========================================

auth_service = Authentication()

# Stores active chatbot sessions
ACTIVE_SESSIONS = {}


# ==========================================
# SESSION MANAGEMENT
# ==========================================

def get_current_session():

    sid = session.get("sid")

    if not sid:
        return None

    return ACTIVE_SESSIONS.get(sid)


# ==========================================
# FRONTEND ROUTES
# ==========================================

@app.get("/")
def serve_index():

    return send_from_directory(
        FRONTEND_DIR,
        "index.html"
    )


@app.get("/css/<path:filename>")
def serve_css(filename):

    return send_from_directory(
        FRONTEND_DIR / "css",
        filename
    )


@app.get("/js/<path:filename>")
def serve_js(filename):

    return send_from_directory(
        FRONTEND_DIR / "js",
        filename
    )


@app.get("/assets/<path:filename>")
def serve_assets(filename):

    return send_from_directory(
        FRONTEND_DIR / "assets",
        filename
    )


# ==========================================
# SESSION API
# ==========================================

@app.get("/api/session")
def check_session():

    current = get_current_session()

    if current is None:

        return jsonify({
            "authenticated": False
        }), 200

    return jsonify({
        "authenticated": True,

        "user": {
            "employee_id": current["employee_id"],
            "username": current["username"],
            "email": current["email"],
            "first_name": current["first_name"],
            "last_name": current["last_name"],
            "role": current["role"],
            "permissions": current["permissions"]
        },

        "history": current["chatbot"].memory.get_history()

    }), 200


# ==========================================
# LOGIN API
# ==========================================

@app.post("/api/login")
def login():

    payload = request.get_json(silent=True) or {}

    # Accept email from the new login system.
    # username is retained for compatibility with the existing frontend.
    email = str(
        payload.get("email") or payload.get("username") or ""
    ).strip()

    password = str(payload.get("password", ""))

    if not email or not password:

        return jsonify({
            "error": "Email and password are required."
        }), 400

    # Verify employee credentials from employees table
    user = auth_service.verify_login(email, password)

    if user is None:

        return jsonify({
            "error": "Invalid email or password."
        }), 401

    # Normalize employee role
    normalized_role = Permissions.normalize_role(
        user.get("role")
    )

    if normalized_role is None:

        return jsonify({
            "error": "Your account role is not authorized."
        }), 403

    # Initialize chatbot for the employee's role
    try:

        chatbot = RAGLLM(
        user_role=normalized_role,
        employee_id=user["employee_id"])

    except Exception:

        app.logger.exception(
            "Chatbot initialization failed."
        )

        return jsonify({
            "error": (
                "Unable to initialize the AI assistant. "
                "Check database and vector store files."
            )
        }), 500

    # Generate a new session ID
    sid = secrets.token_urlsafe(32)

    # Get permissions for the employee role
    permissions = Permissions.get_permissions(
        normalized_role
    )

    # Store employee session
    ACTIVE_SESSIONS[sid] = {

        "employee_id": user["employee_id"],

        "username": user["email"],

        "email": user["email"],

        "first_name": user["first_name"],

        "last_name": user["last_name"],

        "role": normalized_role,

        "permissions": permissions,

        "chatbot": chatbot
    }

    # Create Flask session
    session.clear()
    session["sid"] = sid

    return jsonify({

        "authenticated": True,

        "user": {

            "employee_id": user["employee_id"],

            "username": user["email"],

            "email": user["email"],

            "first_name": user["first_name"],

            "last_name": user["last_name"],

            "role": normalized_role,

            "permissions": permissions
        }

    }), 200


# ==========================================
# CHAT API
# ==========================================

@app.post("/api/chat")
def chat():

    current = get_current_session()

    if current is None:

        session.clear()

        return jsonify({
            "error": "Session expired. Please sign in again."
        }), 401

    payload = request.get_json(silent=True) or {}

    query = str(
        payload.get("query", "")
    ).strip()

    if not query:

        return jsonify({
            "error": "Please enter a question before sending."
        }), 400

    try:

        answer = current["chatbot"].generate_answer(
            query
        )

    except Exception:

        app.logger.exception(
            "Chatbot response generation failed."
        )

        return jsonify({
            "error": (
                "An unexpected error occurred "
                "while processing your question."
            )
        }), 500

    is_denied = (
        isinstance(answer, str)
        and answer.startswith("Access denied.")
    )

    return jsonify({

        "answer": answer,

        "access_denied": is_denied

    }), 200


# ==========================================
# NEW CHAT API
# ==========================================

@app.post("/api/new-chat")
def new_chat():

    current = get_current_session()

    if current is None:

        session.clear()

        return jsonify({
            "error": "Session expired. Please sign in again."
        }), 401

    try:

        current["chatbot"].memory.clear_memory()

    except Exception:

        app.logger.exception(
            "Conversation memory reset failed."
        )

        return jsonify({
            "error": "Unable to reset conversation memory."
        }), 500

    return jsonify({
        "status": "cleared"
    }), 200


# ==========================================
# LOGOUT API
# ==========================================

@app.post("/api/logout")
def logout():

    sid = session.pop("sid", None)

    if sid and sid in ACTIVE_SESSIONS:

        del ACTIVE_SESSIONS[sid]

    session.clear()

    return jsonify({
        "status": "logged_out"
    }), 200


# ==========================================
# RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=False
    )
