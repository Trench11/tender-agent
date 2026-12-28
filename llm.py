"""Общий слой LLM: провайдер на роль, запасные модели, таймаут, проверка JSON.

Провайдер подключается одним ключом в .env (GROQ_API_KEY, OPENROUTER_API_KEY, MISTRAL_API_KEY).
Можно переопределить: CLASSIFIER_PROVIDER=mistral, GROQ_MODELS=модель1,модель2.
Ключи нигде не печатаются. Gemini всегда остаётся последним запасным.
"""
import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

import truststore
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

truststore.inject_into_ssl()
load_dotenv(Path(__file__).parent / ".env")

PROVIDERS = {
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/", "gemini-3.5-flash-lite,gemini-3.1-flash-lite"),
    "groq": ("https://api.groq.com/openai/v1", "openai/gpt-oss-20b"),
    "openrouter": ("https://openrouter.ai/api/v1", "nvidia/nemotron-3.5-super-vl:free"),
    "mistral": ("https://api.mistral.ai/v1", "mistral-small-latest"),
}
# Критик и экстрактор нарочно от разных компаний: модель не проверяет сама себя.
ROLE_CHAIN = {"classifier": [("groq", "openai/gpt-oss-120b"), ("groq", "openai/gpt-oss-20b")],
              "extractor": [],
              "critic": [("groq", "openai/gpt-oss-120b"), ("openrouter", "nvidia/nemotron-3.5-super-vl:free")],
              "scorer": []}       # у Mistral бесплатный тариф не включает API (ошибка 402), включить можно через SCORER_PROVIDER=mistral
TIMEOUT = 20
COOLDOWN = 120      # столько секунд не трогаем модель после сбоя
_down: dict[tuple[str, str], float] = {}


class LLMError(RuntimeError):
    """Ни одна модель не дала пригодный ответ."""


@dataclass
class Result:
    data: object
    provider: str
    model: str
    ms: int
    errors: list[str]


def _has_key(provider: str) -> bool:
    return bool(os.getenv(f"{provider.upper()}_API_KEY", "").strip())


def candidates(role: str) -> list[tuple[str, str]]:
    """Пары (провайдер, модель) по порядку: модели роли, затем Gemini. ROLE_PROVIDER в окружении важнее."""
    forced = os.getenv(f"{role.upper()}_PROVIDER", "").strip().lower()
    if forced and forced not in PROVIDERS:
        raise LLMError(f"Неизвестный провайдер для роли {role}: {forced}")
    out = [] if forced else [c for c in ROLE_CHAIN.get(role, []) if _has_key(c[0])]
    for p in dict.fromkeys([forced or "gemini", "gemini"]):
        if _has_key(p):
            models = os.getenv(f"{p.upper()}_MODELS", "").strip() or PROVIDERS[p][1]
            out += [(p, m.strip()) for m in models.split(",") if m.strip()]
    return out


def parse_json(text: str):
    """JSON из ответа: снимает ```-обёртку и текст вокруг."""
    text = re.sub(r"^\s*```(?:json)?|```\s*$", "", (text or "").strip()).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("в ответе нет JSON")
        return json.loads(text[start:end + 1])


def _call(provider: str, model: str, messages: list[dict]) -> str:
    client = OpenAI(api_key=os.environ[f"{provider.upper()}_API_KEY"], base_url=PROVIDERS[provider][0],
                    timeout=TIMEOUT, max_retries=0)
    resp = client.chat.completions.create(model=model, messages=messages, temperature=0,
                                          response_format={"type": "json_object"})
    return resp.choices[0].message.content


def ask_json(role: str, system: str, user: str, validate, call=_call, skip=0) -> Result:
    """validate(data) возвращает проверенные данные или бросает ValueError.
    skip - сколько первых моделей считать отключёнными (проверка замены на экране агентов)."""
    chain = candidates(role)
    if not chain:
        raise LLMError("Нет ни одного ключа в .env")
    ready = [c for c in chain if _down.get(c, 0) < time.time()] or chain
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    errors = [f"{p}/{m}: switched off for this test" for p, m in ready[:skip]]
    ready = ready[skip:] or ready
    for provider, model in ready:
        t0 = time.time()
        try:
            data = validate(parse_json(call(provider, model, messages)))
            return Result(data, provider, model, int((time.time() - t0) * 1000), errors)
        except (OpenAIError, ValueError, KeyError, TypeError, AttributeError, IndexError) as e:
            status = getattr(e, "status_code", "")
            errors.append(f"{provider}/{model}: {type(e).__name__} {status}".strip())
            if isinstance(e, OpenAIError):
                _down[(provider, model)] = time.time() + COOLDOWN
    raise LLMError("; ".join(errors))
