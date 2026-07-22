import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.document_service import (
    get_document_contexts,
    get_document_overview,
)


def build_answer(
    db: Session,
    question: str,
    category: str | None = None,
    user_id: str | None = None,
    is_admin: bool = False,
):
    overview = get_document_overview(
        db=db,
        category=category,
        user_id=user_id,
        is_admin=is_admin,
    )
    if _is_document_count_question(question):
        return {
            "answer": _format_document_count_answer(overview, category),
            "sources": [],
            "answer_mode": "knowledge_base",
        }

    if not settings.LLM_ENABLED or not settings.LLM_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="LLM service is not configured",
        )

    contexts = get_document_contexts(
        db=db,
        question=question,
        category=category,
        user_id=user_id,
        is_admin=is_admin,
    )
    answer = _request_llm(question, contexts)

    return {
        "answer": answer,
        "sources": [
            {"id": context["id"], "title": context["title"]}
            for context in contexts
        ],
        "answer_mode": "knowledge_base" if contexts else "general",
    }


def _is_document_count_question(question: str) -> bool:
    normalized = question.replace(" ", "").lower()
    refers_to_knowledge_base = "文档" in normalized or "知识库" in normalized
    count_terms = ("多少", "几篇", "几份", "数量", "总数", "一共有", "共有")
    return refers_to_knowledge_base and any(
        term in normalized for term in count_terms
    )


def _format_document_count_answer(
    overview: dict,
    category: str | None,
) -> str:
    scope = f"“{category}”分类中" if category else ""
    category_counts = overview["category_counts"]
    category_text = "、".join(
        f"{name} {count} 篇"
        for name, count in category_counts.items()
    )
    answer = (
        f"当前你有权限访问的企业知识库{scope}共有 "
        f"{overview['document_count']} 篇文档。"
    )
    if category_text:
        answer += f"分类统计：{category_text}。"
    return answer


def _request_llm(question: str, contexts: list[dict]) -> str:
    context_text = _format_contexts(contexts)
    system_prompt = """你是企业知识中心的问答助手。请始终使用中文回答。
当提供了企业知识库上下文时，优先且尽可能依据上下文回答；不要编造文档中不存在的企业政策。
如果上下文无法完整回答问题，可以在明确说明“以下部分来自通用知识”后补充通用知识。
如果没有提供上下文，请先说明“企业知识库中未找到直接相关内容”，然后再用通用知识回答。
回答应清晰、准确、面向企业员工。"""
    user_prompt = f"""企业知识库上下文：
{context_text}

用户问题：{question}
"""
    payload = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
    }
    request = Request(
        f"{settings.LLM_BASE_URL}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.LLM_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=settings.LLM_TIMEOUT_SECONDS) as response:
            response_data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM service returned HTTP {exc.code}",
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise HTTPException(
            status_code=502,
            detail="LLM service is unavailable",
        ) from exc

    try:
        content = response_data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise HTTPException(
            status_code=502,
            detail="LLM service returned an invalid response",
        ) from exc

    if not isinstance(content, str) or not content.strip():
        raise HTTPException(
            status_code=502,
            detail="LLM service returned an empty answer",
        )
    return content.strip()


def _format_contexts(contexts: list[dict]) -> str:
    if not contexts:
        return "（没有匹配到企业知识库文档）"

    return "\n\n".join(
        f"[文档 {index}] 标题：{context['title']}\n"
        f"分类：{context['category']}\n"
        f"摘要：{context['summary']}\n"
        f"正文：{context['content']}"
        for index, context in enumerate(contexts, start=1)
    )
