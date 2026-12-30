from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

SEVERITIES = {"low": 1, "medium": 2, "high": 3, "critical": 4}
STATUSES = ("open", "in_progress", "resolved")


class Bug(db.Model):
    """ORM model for a bug report (OOP + relational database)."""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    severity = db.Column(db.String(10), nullable=False, default="medium")
    status = db.Column(db.String(15), nullable=False, default="open")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    @property
    def priority(self) -> int:
        return SEVERITIES[self.severity]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "severity": self.severity,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
