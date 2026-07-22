from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models import AuditLog, Document, User


def record_audit_log(
    db: Session,
    action: str,
    entity_type: str,
    entity_id: str | None = None,
    actor_id: str | None = None,
    detail: str | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            detail=detail,
        )
    )


def get_audit_logs(db: Session, limit: int = 100):
    logs = db.scalars(
        select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
    ).all()
    actor_ids = {log.actor_id for log in logs if log.actor_id}
    document_ids = {
        log.entity_id
        for log in logs
        if log.entity_type == "document" and log.entity_id
    }
    user_entity_ids = {
        log.entity_id
        for log in logs
        if log.entity_type == "user" and log.entity_id
    }

    users = db.scalars(
        select(User).where(User.id.in_(actor_ids | user_entity_ids))
    ).all()
    documents = db.scalars(
        select(Document).where(Document.id.in_(document_ids))
    ).all()
    users_by_id = {user.id: user for user in users}
    documents_by_id = {document.id: document for document in documents}

    return [
        {
            "id": log.id,
            "actor_id": log.actor_id,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "detail": log.detail,
            "created_at": log.created_at,
            "actor_name": users_by_id[log.actor_id].name
            if log.actor_id in users_by_id
            else None,
            "actor_email": users_by_id[log.actor_id].email
            if log.actor_id in users_by_id
            else None,
            "entity_name": (
                documents_by_id[log.entity_id].title
                if log.entity_type == "document"
                and log.entity_id in documents_by_id
                else users_by_id[log.entity_id].name
                if log.entity_type == "user"
                and log.entity_id in users_by_id
                else None
            ),
        }
        for log in logs
    ]
