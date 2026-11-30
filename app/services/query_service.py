from app.services.llm_service import client, MODEL_NAME


def rewrite_query(query: str, history: list):
    if not history:
        return query

    conversation = "\n".join(
        [f"{message['role']}: {message['content']}" for message in history]
    )

    prompt = f"""
You are a query rewriting assistant for a document Q&A system.

Convert the latest user question into a standalone question
using the conversation history.

Rules:
1. Resolve references such as "it", "they", "their", and "that".
2. Preserve the original meaning.
3. Do not answer the question.
4. If the question is already standalone, return it unchanged.
5. Return only the rewritten question.

Conversation history:
{conversation}

Latest user question:
{query}

Standalone question:
"""

    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)

    return response.text.strip()
