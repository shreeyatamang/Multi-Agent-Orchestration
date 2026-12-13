import os
from dotenv import load_dotenv

load_dotenv()


def get_llm(provider=None):
    provider = provider or os.getenv("LLM_PROVIDER", "groq")

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model="openai/gpt-oss-120b")

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model="llama3.1")

    raise ValueError(f"Unknown provider: {provider}")