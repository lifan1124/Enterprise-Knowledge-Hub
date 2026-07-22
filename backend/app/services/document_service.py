from datetime import datetime, timezone
from math import ceil
from pathlib import Path
import re

from sqlalchemy import desc, func, or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Document, DocumentVersion

_GENERIC_SEARCH_TERMS = {
    "企业",
    "公司",
    "哪些",
    "什么",
    "如何",
    "怎么",
    "要求",
    "规定",
    "政策",
    "流程",
}


def _get_next_document_id(db: Session) -> str:
    document_ids = db.scalars(select(Document.id)).all()
    numbers = []

    for document_id in document_ids:
        suffix = document_id.removeprefix("doc_")
        if suffix.isdigit():
            numbers.append(int(suffix))

    return f"doc_{max(numbers, default=0) + 1:03d}"


def _document_item(document: Document) -> dict:
    return {
        "id": document.id,
        "title": document.title,
        "category": document.category,
        "status": document.status,
        "visibility": document.visibility,
        "updated_at": document.updated_at,
    }


def _document_detail(document: Document) -> dict:
    return {
        "id": document.id,
        "title": document.title,
        "category": document.category,
        "summary": document.summary,
        "content": document.content,
        "status": document.status,
        "visibility": document.visibility,
        "created_by": document.created_by,
        "created_at": document.created_at,
        "updated_at": document.updated_at,
        "original_filename": document.original_filename,
        "file_size": document.file_size,
        "mime_type": document.mime_type,
        "processing_status": document.processing_status,
    }


def _document_query(
    category: str | None = None,
    keyword: str | None = None,
    user_id: str | None = None,
    is_admin: bool = False,
):
    stmt = select(Document).where(
        Document.deleted_at.is_(None),
        Document.status != "archived",
    )

    visibility_filter = [Document.visibility == "public"]
    if user_id:
        visibility_filter.append(Document.created_by == user_id)
    if is_admin:
        visibility_filter.append(Document.visibility != "public")
    stmt = stmt.where(or_(*visibility_filter))

    if category:
        stmt = stmt.where(Document.category == category)

    if keyword:
        stmt = stmt.where(
            or_(
                Document.title.ilike(f"%{keyword}%"),
                Document.summary.ilike(f"%{keyword}%"),
                Document.content.ilike(f"%{keyword}%"),
            )
        )

    return stmt


def get_document_list(
    db: Session,
    category: str | None = None,
    keyword: str | None = None,
):
    documents = db.scalars(
        _document_query(category, keyword).order_by(Document.id)
    ).all()
    return [_document_item(document) for document in documents]


def get_document_page(
    db: Session,
    category: str | None = None,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 20,
    sort_by: str = "updated_at",
    sort_order: str = "desc",
    user_id: str | None = None,
    is_admin: bool = False,
):
    base_query = _document_query(
        category,
        keyword,
        user_id=user_id,
        is_admin=is_admin,
    )
    total = db.scalar(
        select(func.count()).select_from(
            base_query.order_by(None).subquery()
        )
    ) or 0

    sort_column = {
        "title": Document.title,
        "created_at": Document.created_at,
        "updated_at": Document.updated_at,
    }.get(sort_by, Document.updated_at)

    order_expression = (
        desc(sort_column)
        if sort_order == "desc"
        else sort_column.asc()
    )

    documents = db.scalars(
        base_query.order_by(order_expression)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return {
        "items": [_document_item(document) for document in documents],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": ceil(total / page_size) if total else 0,
    }


def get_document_categories(db: Session):
    documents = get_document_list(db)
    return sorted({document["category"] for document in documents})


def get_document_overview(
    db: Session,
    category: str | None = None,
    user_id: str | None = None,
    is_admin: bool = False,
):
    documents = db.scalars(
        _document_query(
            category=category,
            user_id=user_id,
            is_admin=is_admin,
        )
    ).all()
    category_counts: dict[str, int] = {}

    for document in documents:
        category_counts[document.category] = (
            category_counts.get(document.category, 0) + 1
        )

    return {
        "document_count": len(documents),
        "category_counts": dict(sorted(category_counts.items())),
    }


def get_document_contexts(
    db: Session,
    question: str,
    category: str | None = None,
    user_id: str | None = None,
    is_admin: bool = False,
    limit: int | None = None,
):
    """Return relevant documents accessible to the current user."""
    documents = db.scalars(
        _document_query(
            category=category,
            user_id=user_id,
            is_admin=is_admin,
        )
    ).all()
    terms = _build_search_terms(question)
    ranked_documents = []

    for document in documents:
        title = document.title.lower()
        summary = document.summary.lower()
        content = document.content.lower()
        score = sum(
            title.count(term) * 5
            + summary.count(term) * 3
            + content.count(term)
            for term in terms
        )
        # Ignore accidental matches on a single generic term such as "企业".
        if score >= 6 or category:
            ranked_documents.append((score, document))

    ranked_documents.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "id": document.id,
            "title": document.title,
            "category": document.category,
            "summary": document.summary,
            "content": document.content[:settings.LLM_DOCUMENT_MAX_CHARS],
        }
        for _, document in ranked_documents[: limit or settings.LLM_KNOWLEDGE_TOP_K]
    ]


def _build_search_terms(question: str) -> set[str]:
    normalized = question.lower().strip()
    terms = set(re.findall(r"[\u4e00-\u9fff]{2,}|[a-z0-9]{2,}", normalized))
    for phrase in list(terms):
        if all("\u4e00" <= character <= "\u9fff" for character in phrase):
            terms.update(
                phrase[index : index + 2]
                for index in range(len(phrase) - 1)
            )
    terms.difference_update(_GENERIC_SEARCH_TERMS)
    return terms or {normalized}


def get_document_by_id(
    db: Session,
    document_id: str,
    user_id: str | None = None,
    is_admin: bool = False,
):
    document = db.get(Document, document_id)

    if document is None or document.deleted_at is not None:
        return None

    can_view = (
        document.visibility == "public"
        or is_admin
        or document.created_by == user_id
    )
    if not can_view:
        return None

    return _document_detail(document)


def get_document_versions(
    db: Session,
    document_id: str,
    user_id: str | None = None,
    is_admin: bool = False,
):
    if get_document_by_id(db, document_id, user_id, is_admin) is None:
        return None

    versions = db.scalars(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.version_number.desc())
    ).all()

    return [
        {
            "id": version.id,
            "version_number": version.version_number,
            "title": version.title,
            "category": version.category,
            "summary": version.summary,
            "content": version.content,
            "updated_by": version.updated_by,
            "created_at": version.created_at,
        }
        for version in versions
    ]


def _create_document_version(
    db: Session,
    document: Document,
    updated_by: str | None,
) -> None:
    latest_version = db.scalar(
        select(func.max(DocumentVersion.version_number)).where(
            DocumentVersion.document_id == document.id
        )
    ) or 0

    db.add(
        DocumentVersion(
            document_id=document.id,
            version_number=latest_version + 1,
            title=document.title,
            category=document.category,
            summary=document.summary,
            content=document.content,
            updated_by=updated_by,
        )
    )


def create_document(
    db: Session,
    title: str,
    category: str,
    summary: str,
    content: str,
    created_by: str | None = None,
    status: str = "published",
    visibility: str = "public",
):
    new_document = Document(
        id=_get_next_document_id(db),
        title=title,
        category=category,
        summary=summary,
        content=content,
        created_by=created_by,
        status=status,
        visibility=visibility,
        processing_status="ready",
    )

    db.add(new_document)
    db.commit()
    db.refresh(new_document)

    return _document_detail(new_document)


def update_document(
    db: Session,
    document_id: str,
    title: str,
    category: str,
    summary: str,
    content: str,
    updated_by: str | None = None,
    status: str = "published",
    visibility: str = "public",
):
    document = db.get(Document, document_id)

    if document is None or document.deleted_at is not None:
        return None

    _create_document_version(db, document, updated_by)

    document.title = title
    document.category = category
    document.summary = summary
    document.content = content
    document.status = status
    document.visibility = visibility
    document.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(document)

    return _document_detail(document)


def restore_document_version(
    db: Session,
    document_id: str,
    version_number: int,
    updated_by: str | None,
):
    version = db.scalar(
        select(DocumentVersion).where(
            DocumentVersion.document_id == document_id,
            DocumentVersion.version_number == version_number,
        )
    )
    if version is None:
        return None

    document = db.get(Document, document_id)
    if document is None or document.deleted_at is not None:
        return None

    return update_document(
        db=db,
        document_id=document_id,
        title=version.title,
        category=version.category,
        summary=version.summary,
        content=version.content,
        updated_by=updated_by,
        status=document.status,
        visibility=document.visibility,
    )


def get_document_file(
    db: Session,
    document_id: str,
    user_id: str | None = None,
    is_admin: bool = False,
):
    if get_document_by_id(db, document_id, user_id, is_admin) is None:
        return None

    document = db.get(Document, document_id)
    if document is None or not document.file_path:
        return None

    file_path = Path(document.file_path)
    if not file_path.is_file():
        return None

    return document, file_path


def replace_document_file(
    db: Session,
    document_id: str,
    filename: str,
    file_content: bytes,
    parsed_content: str,
    mime_type: str | None,
    updated_by: str,
):
    document = db.get(Document, document_id)
    if document is None or document.deleted_at is not None:
        return None

    safe_filename = Path(filename).name
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{document_id}_{safe_filename}"

    _create_document_version(db, document, updated_by)
    file_path.write_bytes(file_content)
    document.content = parsed_content
    document.summary = " ".join(parsed_content.split())[:200]
    document.original_filename = safe_filename
    document.file_path = str(file_path)
    document.file_size = len(file_content)
    document.mime_type = mime_type
    document.processing_status = "completed"
    document.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(document)
    return _document_detail(document)


def delete_document(db: Session, document_id: str):
    document = db.get(Document, document_id)

    if document is None or document.deleted_at is not None:
        return None

    document.deleted_at = datetime.now(timezone.utc)
    document.status = "archived"
    db.commit()

    return {
        "message": "Document deleted successfully",
        "deleted_id": document_id,
    }


def create_uploaded_document(
    db: Session,
    filename: str,
    file_content: bytes,
    parsed_content: str,
    mime_type: str | None,
    created_by: str,
    category: str,
):
    safe_filename = Path(filename).name
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    document_id = _get_next_document_id(db)
    file_path = upload_dir / f"{document_id}_{safe_filename}"
    file_path.write_bytes(file_content)

    summary = " ".join(parsed_content.split())[:200]

    document = Document(
        id=document_id,
        title=Path(safe_filename).stem,
        category=category,
        summary=summary,
        content=parsed_content,
        status="published",
        visibility="public",
        created_by=created_by,
        original_filename=safe_filename,
        file_path=str(file_path),
        file_size=len(file_content),
        mime_type=mime_type,
        processing_status="completed",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return {
        "id": document.id,
        "filename": safe_filename,
        "processing_status": document.processing_status,
    }
