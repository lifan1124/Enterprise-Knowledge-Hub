from pathlib import Path
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.permissions import require_roles
from app.core.security import get_optional_current_user
from app.db.session import get_db
from app.models import User
from app.services.audit_service import record_audit_log
from app.schemas.document import (
    DocumentCreate,
    DocumentBatchUploadResponse,
    DocumentDeleteResponse,
    DocumentDetail,
    DocumentPage,
    DocumentUpdate,
    DocumentUploadResponse,
    DocumentVersionDetail,
)
from app.services.document_service import (
    create_document,
    create_uploaded_document,
    delete_document,
    get_document_by_id,
    get_document_categories,
    get_document_page,
    get_document_versions,
    get_document_file,
    replace_document_file,
    restore_document_version,
    update_document,
)
from app.services.file_parser_service import extract_text

router = APIRouter(
    prefix="/documents",
    tags=["documents"],
)

ALLOWED_UPLOAD_EXTENSIONS = {".txt", ".pdf", ".docx"}


async def _save_uploaded_document(
    file: UploadFile,
    category: str,
    db: Session,
    current_user: User,
):
    filename = file.filename or "uploaded-file"

    if Path(filename).suffix.lower() not in ALLOWED_UPLOAD_EXTENSIONS:
        raise ValueError("Only .txt, .pdf, and .docx files are supported")

    file_content = await file.read()
    if len(file_content) > settings.MAX_UPLOAD_SIZE:
        raise ValueError("Uploaded file is too large")

    parsed_content = extract_text(filename, file_content)
    document = create_uploaded_document(
        db=db,
        filename=filename,
        file_content=file_content,
        parsed_content=parsed_content,
        mime_type=file.content_type,
        created_by=current_user.id,
        category=category.strip() or "Uncategorized",
    )
    record_audit_log(
        db,
        action="document.upload",
        entity_type="document",
        entity_id=document["id"],
        actor_id=current_user.id,
        detail=f"filename={filename}",
    )
    db.commit()
    return document


@router.get("/", response_model=DocumentPage)
def list_documents(
    category: str | None = None,
    keyword: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Literal["title", "created_at", "updated_at"] = "updated_at",
    sort_order: Literal["asc", "desc"] = "desc",
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    return get_document_page(
        db=db,
        category=category,
        keyword=keyword,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        user_id=current_user.id if current_user else None,
        is_admin=bool(current_user and current_user.role == "admin"),
    )


@router.get("/categories", response_model=list[str])
def list_document_categories(db: Session = Depends(get_db)):
    return get_document_categories(db)


@router.get(
    "/{document_id}/versions",
    response_model=list[DocumentVersionDetail],
)
def list_document_versions(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    versions = get_document_versions(
        db=db,
        document_id=document_id,
        user_id=current_user.id if current_user else None,
        is_admin=bool(current_user and current_user.role == "admin"),
    )

    if versions is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return versions


@router.post("/{document_id}/versions/{version_number}/restore")
def restore_document_version_item(
    document_id: str,
    version_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "editor")),
):
    document = restore_document_version(
        db=db,
        document_id=document_id,
        version_number=version_number,
        updated_by=current_user.id,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Document version not found")

    record_audit_log(
        db,
        action="document.version.restore",
        entity_type="document",
        entity_id=document_id,
        actor_id=current_user.id,
        detail=f"version={version_number}",
    )
    db.commit()
    return document


@router.get("/{document_id}/download")
def download_document_file(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    file_result = get_document_file(
        db=db,
        document_id=document_id,
        user_id=current_user.id if current_user else None,
        is_admin=bool(current_user and current_user.role == "admin"),
    )
    if file_result is None:
        raise HTTPException(status_code=404, detail="Document file not found")

    document, file_path = file_result
    return FileResponse(
        path=file_path,
        media_type=document.mime_type or "application/octet-stream",
        filename=document.original_filename or file_path.name,
    )


@router.put("/{document_id}/file", response_model=DocumentDetail)
async def replace_document_file_item(
    document_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "editor")),
):
    filename = file.filename or "uploaded-file"

    if Path(filename).suffix.lower() not in ALLOWED_UPLOAD_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only .txt, .pdf, and .docx files are supported",
        )

    file_content = await file.read()
    if len(file_content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="Uploaded file is too large")

    try:
        parsed_content = extract_text(filename, file_content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    document = replace_document_file(
        db=db,
        document_id=document_id,
        filename=filename,
        file_content=file_content,
        parsed_content=parsed_content,
        mime_type=file.content_type,
        updated_by=current_user.id,
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    record_audit_log(
        db,
        action="document.file.replace",
        entity_type="document",
        entity_id=document_id,
        actor_id=current_user.id,
        detail=f"filename={filename}",
    )
    db.commit()
    return document


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
)
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form("Uncategorized"),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "editor")
    ),
):
    try:
        return await _save_uploaded_document(file, category, db, current_user)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/upload/batch", response_model=DocumentBatchUploadResponse)
async def upload_document_batch(
    files: list[UploadFile] = File(...),
    category: str = Form("Uncategorized"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "editor")),
):
    results = []

    for file in files:
        filename = file.filename or "uploaded-file"
        try:
            document = await _save_uploaded_document(
                file,
                category,
                db,
                current_user,
            )
            results.append({"filename": filename, **document})
        except ValueError as exc:
            results.append({"filename": filename, "error": str(exc)})

    uploaded_count = sum(1 for result in results if result.get("id"))
    return {
        "uploaded_count": uploaded_count,
        "failed_count": len(results) - uploaded_count,
        "items": results,
    }


@router.get("/{document_id}", response_model=DocumentDetail)
def get_document_detail(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_user),
):
    document = get_document_by_id(
        db,
        document_id,
        user_id=current_user.id if current_user else None,
        is_admin=bool(current_user and current_user.role == "admin"),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return document


@router.post("/", response_model=DocumentDetail)
def create_document_item(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "editor")
    ),
):
    document = create_document(
        db=db,
        title=payload.title,
        category=payload.category,
        summary=payload.summary,
        content=payload.content,
        created_by=current_user.id,
        status=payload.status,
        visibility=payload.visibility,
    )
    record_audit_log(
        db,
        action="document.create",
        entity_type="document",
        entity_id=document["id"],
        actor_id=current_user.id,
    )
    db.commit()
    return document


@router.put("/{document_id}", response_model=DocumentDetail)
def update_document_item(
    document_id: str,
    payload: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "editor")
    ),
):
    updated_document = update_document(
        db=db,
        document_id=document_id,
        title=payload.title,
        category=payload.category,
        summary=payload.summary,
        content=payload.content,
        updated_by=current_user.id,
        status=payload.status,
        visibility=payload.visibility,
    )

    if updated_document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    record_audit_log(
        db,
        action="document.update",
        entity_type="document",
        entity_id=document_id,
        actor_id=current_user.id,
    )
    db.commit()
    return updated_document


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse,
)
def delete_document_item(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin", "editor")
    ),
):
    deleted_result = delete_document(db, document_id)

    if deleted_result is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    record_audit_log(
        db,
        action="document.delete",
        entity_type="document",
        entity_id=document_id,
        actor_id=current_user.id,
    )
    db.commit()
    return deleted_result
