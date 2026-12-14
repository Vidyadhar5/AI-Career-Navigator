import os
from io import BytesIO
from uuid import uuid4

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
from pypdf import PdfReader
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from orchestrator import CareerOrchestrator

load_dotenv()

ALLOWED_EXTENSIONS = {"pdf", "txt"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "local-demo-change-this-secret"),
    MAX_CONTENT_LENGTH=MAX_UPLOAD_BYTES,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
orchestrator = CareerOrchestrator()
SESSION_STATES = {}


def json_error(message, status=400):
    return jsonify({"error": message}), status


def get_state():
    state_id = session.get("career_state_id")
    return SESSION_STATES.get(state_id, {}) if state_id else {}


def save_state(state):
    state_id = session.get("career_state_id")
    if not state_id:
        state_id = uuid4().hex
        session["career_state_id"] = state_id
    SESSION_STATES[state_id] = state
    session.modified = True


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/state")
def api_state():
    return jsonify(get_state())


@app.post("/api/upload")
def upload_resume():
    upload = request.files.get("resume")
    if upload is None or not upload.filename:
        return json_error("Choose a PDF or TXT resume to upload.")

    filename = secure_filename(upload.filename)
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in ALLOWED_EXTENSIONS:
        return json_error("Unsupported file type. Please upload a PDF or TXT file.")

    content = upload.read(MAX_UPLOAD_BYTES + 1)
    if not content:
        return json_error("The selected resume is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        return json_error("Resume file must be 5 MB or smaller.")

    try:
        if extension == "txt":
            text = content.decode("utf-8-sig")
        else:
            reader = PdfReader(BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except (UnicodeDecodeError, ValueError, OSError) as exc:
        return json_error("We could not read that file. Please check the file and try again.")
    except Exception as exc:
        app.logger.warning("Resume parsing failed: %s", exc)
        return json_error("We could not extract text from that PDF. Try a text-based PDF or TXT file.")

    text = text.strip()
    if not text:
        return json_error("No readable text was found. Try a text-based PDF or TXT file.")

    state = get_state()
    state.update({"resume_text": text, "resume_name": filename})
    save_state(state)
    return jsonify({"filename": filename, "characters": len(text)})


@app.post("/api/analyze")
def analyze_resume():
    payload = request.get_json(silent=True) or {}
    state = get_state()
    text = payload.get("resume_text") or state.get("resume_text", "")
    if not isinstance(text, str) or len(text.strip()) < 20:
        return json_error("Upload a resume or paste at least 20 characters of resume text.")

    student = {
        "education": str(payload.get("education", ""))[:160],
        "interests": str(payload.get("interests", ""))[:400],
        "experience_level": str(payload.get("experience_level", "student"))[:40],
    }
    try:
        result = orchestrator.analyze_profile(text, student)
    except Exception:
        app.logger.exception("Career analysis failed")
        return json_error("Analysis could not be completed. Please try again.", 500)

    state.update(result)
    state["resume_text"] = text.strip()
    state["student"] = student
    state.pop("selected_career", None)
    state.pop("skill_gap", None)
    state.pop("roadmap", None)
    state.pop("interview", None)
    save_state(state)
    return jsonify(state)


@app.post("/api/career/select")
def select_career():
    payload = request.get_json(silent=True) or {}
    state = get_state()
    if not state.get("profile") or not state.get("careers"):
        return json_error("Analyze your resume before selecting a career.", 409)

    career_id = str(payload.get("career_id", ""))
    career = next((item for item in state["careers"] if item["id"] == career_id), None)
    if career is None:
        return json_error("That career option is no longer available. Analyze your resume again.")

    gap = orchestrator.analyze_skill_gap(state["profile"], career)
    state.update({"selected_career": career, "skill_gap": gap})
    state.pop("roadmap", None)
    state.pop("interview", None)
    save_state(state)
    return jsonify({"selected_career": career, "skill_gap": gap})


@app.post("/api/roadmap")
def generate_roadmap():
    state = get_state()
    if not state.get("selected_career") or not state.get("skill_gap"):
        return json_error("Select a career to generate your personalized roadmap.", 409)
    roadmap = orchestrator.generate_roadmap(
        state["profile"], state["selected_career"], state["skill_gap"]
    )
    state["roadmap"] = roadmap
    save_state(state)
    return jsonify(roadmap)


@app.post("/api/interview")
def generate_interview():
    state = get_state()
    if not state.get("selected_career"):
        return json_error("Select a career to prepare your interview.", 409)
    interview = orchestrator.generate_interview(
        state["profile"], state["selected_career"]
    )
    state["interview"] = interview
    save_state(state)
    return jsonify(interview)


@app.post("/api/tasks/complete")
def complete_task():
    payload = request.get_json(silent=True) or {}
    task_id = str(payload.get("task_id", ""))
    done = payload.get("done")
    if not task_id or not isinstance(done, bool):
        return json_error("A task ID and completion status are required.")

    state = get_state()
    roadmap = state.get("roadmap")
    if not roadmap:
        return json_error("Generate your roadmap before updating task progress.", 409)
    task = next(
        (task for week in roadmap["weeks"] for task in week["tasks"] if task["id"] == task_id),
        None,
    )
    if task is None:
        return json_error("That roadmap task was not found.")
    task["done"] = done
    total = sum(len(week["tasks"]) for week in roadmap["weeks"])
    completed = sum(
        task_item["done"]
        for week in roadmap["weeks"]
        for task_item in week["tasks"]
    )
    roadmap["progress"] = round(completed / total * 100) if total else 0
    state["roadmap"] = roadmap
    save_state(state)
    return jsonify({"progress": roadmap["progress"]})


@app.post("/api/reset")
def reset():
    state_id = session.pop("career_state_id", None)
    if state_id:
        SESSION_STATES.pop(state_id, None)
    return jsonify({"ok": True})


@app.errorhandler(RequestEntityTooLarge)
def handle_too_large(_error):
    return json_error("Resume file must be 5 MB or smaller.", 413)


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
