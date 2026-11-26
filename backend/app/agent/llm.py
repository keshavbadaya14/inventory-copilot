from langchain_groq import ChatGroq

from app.config.settings import settings


def get_llm() -> ChatGroq:
    """
    Create and return the Groq chat model.
    """

    return ChatGroq(
        model=settings.groq_model,
        temperature=0,
        api_key=settings.groq_api_key,
        streaming=True,
    )