import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / '.env')
os.environ.setdefault('CREWAI_DISABLE_TELEMETRY', 'true')
os.environ.setdefault('OTEL_SDK_DISABLED', 'true')
os.environ['CREWAI_TRACING_ENABLED'] = 'false'


def obter_chave(nome: str) -> str:
    chave = os.getenv(nome, '').strip()
    if not chave:
        raise ValueError(f'Configure {nome} no arquivo .env.')
    return chave


def criar_llm(modelo: str | None = None):
    from crewai import LLM

    chave = obter_chave('GROQ_API_KEY')
    modelo = modelo or os.getenv('LLM_MODEL') or 'groq/openai/gpt-oss-120b'
    return LLM(model=modelo, api_key=chave, temperature=0.2, timeout=120)
