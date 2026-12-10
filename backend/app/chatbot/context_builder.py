from app.chatbot.guardrails import redact
from app.chatbot.prompts import SYSTEM
from app.core.config import get_settings
from app.models import User


def build_context(
    message: str, actor: User | None, history: list[dict] | None, documents: list[tuple[str, str]]
) -> list[dict]:
    context = [
        {"role": "system", "content": SYSTEM + "\nKnowledge:\n" + "\n".join(text for _, text in documents)}
    ]
    context.append(
        {
            "role": "system",
            "content": "Authenticated account role: "
            + (actor.role.value if actor else "guest")
            + ". Use this when the user asks about their role.",
        }
    )
    context.extend(
        {"role": item["role"], "content": redact(item["content"], actor)}
        for item in (history or [])[-get_settings().chatbot_max_history :]
    )
    context.append({"role": "user", "content": redact(message, actor)})
    return context
