import json
import logging

from pydantic import ValidationError

from app.chatbot import fallback
from app.chatbot.context_builder import build_context
from app.chatbot.guardrails import provider_summary
from app.chatbot.knowledge_loader import retrieve
from app.chatbot.providers.gemini_provider import GeminiProvider
from app.chatbot.providers.openai_provider import OpenAIProvider
from app.chatbot.tool_registry import definitions, execute
from app.core.config import get_settings
from app.exceptions import AppError, require

logger = logging.getLogger(__name__)


def answer(db, actor, message, history=None):
    config = get_settings()
    require(config.chatbot_enabled, "Chatbot disabled", 503)
    docs = retrieve(message)
    result = {
        "session_id": None,
        "message_id": None,
        "reply": "",
        "mode": "fallback",
        "sources": [name for name, _ in docs],
        "structured_results": [],
        "suggested_actions": ["/assistant"],
    }
    key = config.openai_api_key if config.ai_provider == "openai" else config.gemini_api_key
    if config.ai_provider != "none" and key and config.ai_model:
        provider = OpenAIProvider(config) if config.ai_provider == "openai" else GeminiProvider(config)
        messages = build_context(message, actor, history, docs)
        calls_used = 0
        try:
            for _ in range(config.chatbot_max_tool_calls + 1):
                response = provider.complete(messages, definitions(actor))
                if not response.calls:
                    require(bool(response.text.strip()), "Empty provider response", 502)
                    result.update(reply=response.text, mode=config.ai_provider)
                    return result
                require(
                    calls_used + len(response.calls) <= config.chatbot_max_tool_calls,
                    "Assistant tool limit reached",
                    429,
                )
                messages.append(response.raw)
                for call in response.calls:
                    calls_used += 1
                    try:
                        data = execute(db, actor, call["name"], call["arguments"])
                        result["structured_results"].append({"tool": call["name"], "data": data})
                        summary = provider_summary(data)
                    except (AppError, ValidationError) as error:
                        summary = {
                            "error": error.message if isinstance(error, AppError) else "Invalid tool input"
                        }
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": call["id"],
                            "name": call["name"],
                            "content": json.dumps(summary),
                        }
                    )
        except Exception:
            # No provider body, user message or secret is logged.
            logger.warning("AI provider unavailable; using local fallback")
    quick = fallback.quick_reply(message, actor)
    if quick:
        result["reply"] = quick
        return result
    name, args = fallback.intent(message, actor)
    try:
        data = execute(db, actor, name, args)
        result["structured_results"].append({"tool": name, "data": data})
        result["reply"] = fallback.reply(name, data, message)
    except (AppError, ValidationError) as error:
        result["reply"] = (
            error.message
            if isinstance(error, AppError)
            else "Please supply a valid request ID or blood group."
        ) + " Use an authorized account or ask for general application guidance."
    return result
