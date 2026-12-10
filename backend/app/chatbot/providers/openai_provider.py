import json

from app.chatbot.providers.base import Provider, ProviderResult


class OpenAIProvider(Provider):
    def complete(self, messages, tools):
        body = {
            "model": self.config.ai_model,
            "messages": [
                {
                    key: value
                    for key, value in item.items()
                    if key in {"role", "content", "tool_calls", "tool_call_id", "refusal"}
                }
                for item in messages
            ],
            "max_completion_tokens": self.config.chatbot_max_tokens,
        }
        if tools:
            body["tools"] = tools
        result = self.post(
            "https://api.openai.com/v1/chat/completions",
            {"Authorization": "Bearer " + self.config.openai_api_key},
            body,
        )
        message = result["choices"][0]["message"]
        calls = [
            {
                "id": c["id"],
                "name": c["function"]["name"],
                "arguments": json.loads(c["function"]["arguments"]),
            }
            for c in message.get("tool_calls", [])
        ]
        return ProviderResult(text=message.get("content") or "", calls=calls, raw=message)
