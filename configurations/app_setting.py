import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:0.6b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "company_faqs")

PROMPT_PATH = "configurations/prompts.yaml"
PROMPT_VERSION = "v1"
PROMPT_NAME = "faq_agent"
