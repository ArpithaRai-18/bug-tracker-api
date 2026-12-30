from flask import Blueprint, jsonify, request
from .models import db, Bug, SEVERITIES, STATUSES
from .triage import TriageQueue
from .llm import summarize_bug

api = Blueprint("api", __name__)


def _error(msg, code=400):
    return jsonify({"error": msg}), code


@api.get("/health")
def health():
    return jsonify({"status": "ok"})


@api.post("/bugs")
def create_bug():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    severity = data.get("severity", "medium")
    if not title:
        return _error("title is required")
    if severity not in SEVERITIES:
        return _error(f"severity must be one of {list(SEVERITIES)}")
    bug = Bug(title=title, description=data.get("description", ""), severity=severity)
    db.session.add(bug)
    db.session.commit()
    return jsonify(bug.to_dict()), 201


@api.get("/bugs")
def list_bugs():
    query = Bug.query
    status = request.args.get("status")
    severity = request.args.get("severity")
    if status:
        query = query.filter_by(status=status)
    if severity:
        query = query.filter_by(severity=severity)
    return jsonify([b.to_dict() for b in query.order_by(Bug.id).all()])


@api.get("/bugs/next")
def next_bug():
    """Return the bug to work on next, using the heap-based triage queue."""
    open_bugs = Bug.query.filter_by(status="open").all()
    bug_id = TriageQueue.from_bugs(open_bugs).pop()
    if bug_id is None:
        return _error("no open bugs", 404)
    return jsonify(db.session.get(Bug, bug_id).to_dict())


@api.get("/bugs/<int:bug_id>")
def get_bug(bug_id):
    bug = db.session.get(Bug, bug_id)
    return jsonify(bug.to_dict()) if bug else _error("bug not found", 404)


@api.patch("/bugs/<int:bug_id>")
def update_bug(bug_id):
    bug = db.session.get(Bug, bug_id)
    if not bug:
        return _error("bug not found", 404)
    data = request.get_json(silent=True) or {}
    if "status" in data:
        if data["status"] not in STATUSES:
            return _error(f"status must be one of {list(STATUSES)}")
        bug.status = data["status"]
    if "severity" in data:
        if data["severity"] not in SEVERITIES:
            return _error(f"severity must be one of {list(SEVERITIES)}")
        bug.severity = data["severity"]
    for field in ("title", "description"):
        if field in data:
            setattr(bug, field, data[field])
    db.session.commit()
    return jsonify(bug.to_dict())


@api.delete("/bugs/<int:bug_id>")
def delete_bug(bug_id):
    bug = db.session.get(Bug, bug_id)
    if not bug:
        return _error("bug not found", 404)
    db.session.delete(bug)
    db.session.commit()
    return "", 204


@api.post("/bugs/<int:bug_id>/summarize")
def summarize(bug_id):
    bug = db.session.get(Bug, bug_id)
    if not bug:
        return _error("bug not found", 404)
    return jsonify(summarize_bug(bug.title, bug.description))
