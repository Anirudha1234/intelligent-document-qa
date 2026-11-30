import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = os.getenv("GEMINI_MODEL")


def generate_answer(query: str, context: list, history: list = None):
    history = history or []

    conversation = "\n".join(
        [f"{message['role']}: {message['content']}" for message in history]
    )

    context_text = "\n\n".join(
        [
            f"Source: Page {item['metadata']['page_number']}\n" f"{item['text']}"
            for item in context
        ]
    )

    prompt = f"""
You are an intelligent document question-answering assistant.

Answer the latest user question using the supplied document context.

Rules:
1. Answer only when the document context directly contains information relevant to the question.
2. Do not assume that a retrieved chunk is relevant just because it was returned by the retriever.
3. Do not interpret unrelated uses of words such as "eligibility", "bank", or "account" as answers to the question.
4. If the context does not directly answer the question, clearly say that the information could not be found in the retrieved document context.
5. Never guess or substitute a different topic.
6. Mention source page numbers wherever possible.
7. Use conversation history only to understand follow-up questions, not as factual evidence.

CONVERSATION HISTORY:
{conversation}

DOCUMENT CONTEXT:
{context_text}

LATEST USER QUESTION:
{query}

ANSWER:
"""

    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)

    return response.text
