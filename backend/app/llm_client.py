import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

BACKEND_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BACKEND_DIR / ".env")


@lru_cache(maxsize=1)
def get_llm_client() -> OpenAI:
    base_url = os.getenv("AZURE_OPENAI_BASE_URL")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")

    if not base_url or not api_key:
        raise RuntimeError("Azure OpenAI configuration is missing.")

    return OpenAI(
        base_url=base_url,
        api_key=api_key,
        timeout=30.0,
        max_retries=1,
    )


def get_deployment_name() -> str:
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

    if not deployment:
        raise RuntimeError("Azure deployment name is missing.")

    return deployment