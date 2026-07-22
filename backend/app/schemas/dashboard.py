from pydantic import BaseModel


class DashboardDocumentPreview(BaseModel):
    id: str
    title: str
    category: str


class DashboardCategoryStat(BaseModel):
    category: str
    count: int


class DashboardSummary(BaseModel):
    document_count: int
    user_count: int
    category_count: int
    ai_question_count: int
    recent_documents: list[DashboardDocumentPreview]
    top_categories: list[DashboardCategoryStat]