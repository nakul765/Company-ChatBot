import secrets
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory, session

from auth.authentication import Authentication
from auth.permissions import Permissions
from llm.rag_llm import RAGLLM


BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = Flask(__name__, static_folder=None)
app.secret_key = secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

auth_service = Authentication()
ACTIVE_SESSIONS = {}


def get_current_session():
    sid = session.get("sid")
    if not sid:
        return None
    return ACTIVE_SESSIONS.get(sid)


@app.get("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/css/<path:filename>")
def serve_css(filename):
    return send_from_directory(FRONTEND_DIR / "css", filename)


@app.get("/js/<path:filename>")
def serve_js(filename):
    return send_from_directory(FRONTEND_DIR / "js", filename)


@app.get("/assets/<path:filename>")
def serve_assets(filename):
    return send_from_directory(FRONTEND_DIR / "assets", filename)


@app.get("/api/session")
def check_session():
    current = get_current_session()
    if current is None:
        return jsonify({"authenticated": False}), 200

    return jsonify({
        "authenticated": True,
        "user": {
            "username": current["username"],
            "role": current["role"],
            "permissions": current["permissions"]
        },
        "history": current["chatbot"].memory.get_history()
    }), 200


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    user = auth_service.verify_login(username, password)
    if user is None:
        return jsonify({"error": "Invalid username or password."}), 401

    normalized_role = Permissions.normalize_role(user.get("role"))
    if normalized_role is None:
        return jsonify({"error": "Your account role is not authorized."}), 403

    try:
        chatbot = RAGLLM(user_role=normalized_role)
    except Exception:
        return jsonify({
            "error": "Unable to initialize the AI assistant. Check database and vector store files."
        }), 500

    sid = secrets.token_urlsafe(32)
    permissions = Permissions.get_permissions(normalized_role)

    ACTIVE_SESSIONS[sid] = {
        "username": user["username"],
        "role": normalized_role,
        "permissions": permissions,
        "chatbot": chatbot
    }

    session.clear()
    session["sid"] = sid

    return jsonify({
        "authenticated": True,
        "user": {
            "username": user["username"],
            "role": normalized_role,
            "permissions": permissions
        }
    }), 200


@app.post("/api/chat")
def chat():
    current = get_current_session()
    if current is None:
        session.clear()
        return jsonify({"error": "Session expired. Please sign in again."}), 401

    payload = request.get_json(silent=True) or {}
    query = str(payload.get("query", "")).strip()

    if not query:
        return jsonify({"error": "Please enter a question before sending."}), 400

    try:
        answer = current["chatbot"].generate_answer(query)
    except Exception:
        return jsonify({
            "error": "An unexpected error occurred while processing your question."
        }), 500

    is_denied = isinstance(answer, str) and answer.startswith("Access denied.")

    return jsonify({
        "answer": answer,
        "access_denied": is_denied
    }), 200


@app.post("/api/new-chat")
def new_chat():
    current = get_current_session()
    if current is None:
        session.clear()
        return jsonify({"error": "Session expired. Please sign in again."}), 401

    try:
        current["chatbot"].memory.clear_memory()
    except Exception:
        return jsonify({"error": "Unable to reset conversation memory."}), 500

    return jsonify({"status": "cleared"}), 200


@app.post("/api/logout")
def logout():
    sid = session.pop("sid", None)
    if sid and sid in ACTIVE_SESSIONS:
        del ACTIVE_SESSIONS[sid]
    session.clear()
    return jsonify({"status": "logged_out"}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=False)