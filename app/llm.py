import os
from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import ChatNVIDIA

load_dotenv()

FAST_MODEL = os.getenv("NIM_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")
STRONG_MODEL = os.getenv("NIM_MODEL_STRONG", "nvidia/nemotron-3-ultra-550b-a55b")


def get_llm(strong: bool = False, temperature: float = 0.0):
    model = STRONG_MODEL if strong else FAST_MODEL
    return ChatNVIDIA(model=model, temperature=temperature, max_tokens=4096)