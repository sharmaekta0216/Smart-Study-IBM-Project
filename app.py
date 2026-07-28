"""
Smart Study Generator — Flask Backend
Powered by IBM watsonx.ai
"""

import os
import json
import re
from flask import Flask, request, jsonify, send_from_directory
from ibm_watsonx_ai import APIClient, Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# ---------------------------------------------------------------------------
# Configuration  (set these via environment variables or a .env file)
# ---------------------------------------------------------------------------
WATSONX_API_KEY  = os.getenv("WATSONX_API_KEY", "YOUR_IBM_WATSONX_API_KEY")
WATSONX_URL      = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
WATSONX_PROJECT  = os.getenv("WATSONX_PROJECT_ID", "YOUR_PROJECT_ID")
MODEL_ID         = os.getenv("WATSONX_MODEL_ID", "ibm/granite-13b-instruct-v2")
FRONTEND_DIR     = os.getenv("FRONTEND_DIR", "smart-study-generator")

# ---------------------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------------------
app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")


# ---------------------------------------------------------------------------
# watsonx.ai client (lazy singleton)
# ---------------------------------------------------------------------------
_model: ModelInference | None = None

def get_model() -> ModelInference:
    global _model
    if _model is None:
        credentials = Credentials(url=WATSONX_URL, api_key=WATSONX_API_KEY)
        client = APIClient(credentials)
        _model = ModelInference(
            model_id=MODEL_ID,
            api_client=client,
            project_id=WATSONX_PROJECT,
            params={
                GenParams.DECODING_METHOD: "greedy",
                GenParams.MAX_NEW_TOKENS: 1024,
                GenParams.MIN_NEW_TOKENS: 30,
                GenParams.TEMPERATURE: 0.3,
                GenParams.REPETITION_PENALTY: 1.1,
            },
        )
    return _model


def generate_text(prompt: str) -> str:
    """Send a prompt to watsonx.ai and return the generated text."""
    model = get_model()
    response = model.generate_text(prompt=prompt)
    return response.strip()


# ---------------------------------------------------------------------------
# Prompt helpers
# ---------------------------------------------------------------------------
def _summary_prompt(notes: str) -> str:
    return (
        "You are an expert academic tutor. Read the study notes below and produce a "
        "concise, well-structured summary that captures every key concept. "
        "Use bullet points where appropriate.\n\n"
        f"### Study Notes:\n{notes}\n\n"
        "### Summary:"
    )


def _quiz_prompt(notes: str, num_questions: int = 5) -> str:
    return (
        f"You are an exam question designer. Based on the study notes below, create exactly "
        f"{num_questions} multiple-choice questions. "
        "Format your response as a JSON array where each element has the keys: "
        '"question", "options" (array of 4 strings), "answer" (the correct option string), '
        '"explanation" (one sentence). Output ONLY valid JSON — no extra text.\n\n'
        f"### Study Notes:\n{notes}\n\n"
        "### Quiz JSON:"
    )


def _flashcard_prompt(notes: str, num_cards: int = 6) -> str:
    return (
        f"You are a study assistant. Based on the study notes below, create exactly "
        f"{num_cards} flashcards for spaced-repetition practice. "
        "Format your response as a JSON array where each element has the keys: "
        '"front" (term or question) and "back" (definition or answer). '
        "Output ONLY valid JSON — no extra text.\n\n"
        f"### Study Notes:\n{notes}\n\n"
        "### Flashcards JSON:"
    )


def _extract_json(raw: str):
    """Best-effort JSON extraction from model output."""
    # Try direct parse first
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    # Find the first [...] or {...} block
    match = re.search(r"(\[.*\]|\{.*\})", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    return None


# ---------------------------------------------------------------------------
# Routes — static frontend
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


# ---------------------------------------------------------------------------
# API — /api/summarise
# ---------------------------------------------------------------------------
@app.post("/api/summarise")
def api_summarise():
    """
    POST /api/summarise
    Body: { "notes": "..." }
    Returns: { "summary": "..." }
    """
    data = request.get_json(force=True, silent=True) or {}
    notes = (data.get("notes") or "").strip()
    if not notes:
        return jsonify({"error": "Field 'notes' is required."}), 400

    try:
        summary = generate_text(_summary_prompt(notes))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"summary": summary})


# ---------------------------------------------------------------------------
# API — /api/quiz
# ---------------------------------------------------------------------------
@app.post("/api/quiz")
def api_quiz():
    """
    POST /api/quiz
    Body: { "notes": "...", "num_questions": 5 }
    Returns: { "quiz": [ { "question", "options", "answer", "explanation" }, ... ] }
    """
    data = request.get_json(force=True, silent=True) or {}
    notes = (data.get("notes") or "").strip()
    if not notes:
        return jsonify({"error": "Field 'notes' is required."}), 400

    num_q = min(max(int(data.get("num_questions", 5)), 1), 15)

    try:
        raw = generate_text(_quiz_prompt(notes, num_q))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    quiz = _extract_json(raw)
    if quiz is None:
        return jsonify({"error": "Model returned invalid JSON.", "raw": raw}), 502

    return jsonify({"quiz": quiz})


# ---------------------------------------------------------------------------
# API — /api/flashcards
# ---------------------------------------------------------------------------
@app.post("/api/flashcards")
def api_flashcards():
    """
    POST /api/flashcards
    Body: { "notes": "...", "num_cards": 6 }
    Returns: { "flashcards": [ { "front", "back" }, ... ] }
    """
    data = request.get_json(force=True, silent=True) or {}
    notes = (data.get("notes") or "").strip()
    if not notes:
        return jsonify({"error": "Field 'notes' is required."}), 400

    num_cards = min(max(int(data.get("num_cards", 6)), 1), 20)

    try:
        raw = generate_text(_flashcard_prompt(notes, num_cards))
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    cards = _extract_json(raw)
    if cards is None:
        return jsonify({"error": "Model returned invalid JSON.", "raw": raw}), 502

    return jsonify({"flashcards": cards})


# ---------------------------------------------------------------------------
# API — /api/demo  (uses the bundled Computer_Science_Notes.txt)
# ---------------------------------------------------------------------------
@app.get("/api/demo")
def api_demo():
    """
    GET /api/demo?mode=summary|quiz|flashcards&num=5
    Runs a demo using the local Computer_Science_Notes.txt sample file.
    """
    mode = request.args.get("mode", "summary").lower()
    num  = int(request.args.get("num", 5))

    notes_path = os.path.join(os.path.dirname(__file__), "Computer_Science_Notes.txt")
    if not os.path.exists(notes_path):
        return jsonify({"error": "Demo notes file not found."}), 404

    with open(notes_path, encoding="utf-8") as fh:
        notes = fh.read()

    try:
        if mode == "summary":
            result = generate_text(_summary_prompt(notes))
            return jsonify({"summary": result})

        elif mode == "quiz":
            raw = generate_text(_quiz_prompt(notes, min(num, 15)))
            quiz = _extract_json(raw)
            if quiz is None:
                return jsonify({"error": "Model returned invalid JSON.", "raw": raw}), 502
            return jsonify({"quiz": quiz})

        elif mode == "flashcards":
            raw = generate_text(_flashcard_prompt(notes, min(num, 20)))
            cards = _extract_json(raw)
            if cards is None:
                return jsonify({"error": "Model returned invalid JSON.", "raw": raw}), 502
            return jsonify({"flashcards": cards})

        else:
            return jsonify({"error": f"Unknown mode '{mode}'. Use summary, quiz, or flashcards."}), 400

    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/health")
def health():
    return jsonify({"status": "ok", "model": MODEL_ID})


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    print(f"  Smart Study Generator backend starting on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
