from sqlalchemy.orm import Session
from models import AuditLogModel


def record_audit_log(
    db: Session,
    action: str,
    target: str,
    details: str,
    actor: str = "SOC-Analyst",
):
    entry = AuditLogModel(
        actor=actor,
        action=action,
        target=target,
        details=details,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry