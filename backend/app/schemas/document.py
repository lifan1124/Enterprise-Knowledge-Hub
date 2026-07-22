from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


DocumentStatus = Literal["draft", "published", "archived"]
DocumentVisibility = Literal["public", "private", "department"]


class DocumentItem(BaseModel):
    id: str
    title: str
    category: str
    status: str
    visibility: str
    updated_at: datetime


class DocumentDetail(BaseModel):
    id: str
    title: str
    category: str
    summary: str
    content: str
    status: str
    visibility: str
    created_by: str | None
    created_at: datetime
    updated_at: datetime
    original_filename: str | None
    file_size: int | None
    mime_type: str | None
    processing_status: str


class DocumentPage(BaseModel):
    items: list[DocumentItem]
    total: int
    page: int
    page_size: int
    pages: int


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    summary: str = Field(min_length=1)
    content: str = Field(min_length=1)
    status: DocumentStatus = "published"
    visibility: DocumentVisibility = "public"


class DocumentUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    summary: str = Field(min_length=1)
    content: str = Field(min_length=1)
    status: DocumentStatus = "published"
    visibility: DocumentVisibility = "public"


class DocumentDeleteResponse(BaseModel):
    message: str
    deleted_id: str


class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    processing_status: str


class DocumentBatchUploadItem(BaseModel):
    filename: str
    id: str | None = None
    processing_status: str | None = None
    error: str | None = None


class DocumentBatchUploadResponse(BaseModel):
    uploaded_count: int
    failed_count: int
    items: list[DocumentBatchUploadItem]


class DocumentVersionDetail(BaseModel):
    id: int
    version_number: int
    title: str
    category: str
    summary: str
    content: str
    updated_by: str | None
    created_at: datetime
