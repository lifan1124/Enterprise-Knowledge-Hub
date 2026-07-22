from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Document, User


def init_user_data(db: Session):
    admin = db.scalar(
        select(User).where(User.email == "admin@example.com")
    )

    if admin is None:
        db.add(
            User(
                id="user_001",
                email="admin@example.com",
                name="Admin",
                hashed_password=hash_password("Admin123456"),
                is_active=True,
                role="admin",
            )
        )
    else:
        admin.role = "admin"
        admin.is_active = True
        if not admin.hashed_password:
            admin.hashed_password = hash_password("Admin123456")

    editor = db.scalar(
        select(User).where(User.email == "editor@example.com")
    )

    if editor is None:
        db.add(
            User(
                id="user_002",
                email="editor@example.com",
                name="Editor",
                hashed_password=hash_password("Editor123456"),
                is_active=True,
                role="editor",
            )
        )
    else:
        editor.role = "editor"
        editor.is_active = True
        if not editor.hashed_password:
            editor.hashed_password = hash_password("Editor123456")

    db.commit()


def init_document_data(db: Session):
    seed_documents = [
        Document(
            id="doc_001",
            title="Employee Handbook",
            category="HR",
            summary="Company policies, leave rules, and onboarding guidance.",
            content="This handbook contains the core HR policies for all employees.",
        ),
        Document(
            id="doc_002",
            title="Finance Reimbursement Policy",
            category="Finance",
            summary="Rules and approval flow for employee reimbursements.",
            content="All reimbursement requests must include receipts and manager approval.",
        ),
        Document(
            id="doc_003",
            title="IT Security Guidelines",
            category="IT",
            summary="Password, device, and access control requirements.",
            content="Employees must use strong passwords and follow device security rules.",
        ),
    ]

    for seed_document in seed_documents:
        if db.get(Document, seed_document.id) is None:
            db.add(seed_document)

    db.commit()
