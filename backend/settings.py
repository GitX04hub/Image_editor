import os

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
VISION_MODEL = os.getenv("OPENAI_VISION_MODEL", "gpt-5")
IMAGE_EDIT_MODEL = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")
EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")


def require_openai_key():
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY was not found. Add it to your .env file.")

    return OPENAI_API_KEY
