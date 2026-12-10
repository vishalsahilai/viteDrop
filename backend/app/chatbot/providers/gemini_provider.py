import json
from urllib.parse import quote

from app.chatbot.providers.base import Provider, ProviderResult


class GeminiProvider(Provider):
    def complete(self, messages, tools):
        contents = []
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")
        for message in messages:
            if message["role"] == "system":
                continue
            if message.get("_gemini_parts"):
                contents.append({"role": "model", "parts": message["_gemini_parts"]})
            elif message["role"] == "tool":
                contents.append(
                    {
                        "role": "user",
                        "parts": [
                            {
                                "functionResponse": {
                                    "name": message["name"],
                                    "response": json.loads(message["content"]),
                                }
                            }
                        ],
                    }
                )
            else:
                contents.append(
                    {
                        "role": "model" if message["role"] == "assistant" else "user",
                        "parts": [{"text": message.get("content") or ""}],
                    }
                )
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": contents,
            "generationConfig": {"maxOutputTokens": self.config.chatbot_max_tokens},
        }
        if tools:
            body["tools"] = [
                {
                    "functionDeclarations": [
                        {
                            "name": t["function"]["name"],
                            "description": t["function"]["description"],
                            "parametersJsonSchema": t["function"]["parameters"],
                        }
                        for t in tools
                    ]
                }
            ]
        result = self.post(
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + quote(self.config.ai_model, safe="")
            + ":generateContent",
            {"x-goog-api-key": self.config.gemini_api_key},
            body,
        )
        parts = result["candidates"][0]["content"]["parts"]
        calls = [
            {
                "id": f"gemini-{i}",
                "name": p["functionCall"]["name"],
                "arguments": p["functionCall"].get("args", {}),
            }
            for i, p in enumerate(parts)
            if "functionCall" in p
        ]
        return ProviderResult(
            text="".join(p.get("text", "") for p in parts),
            calls=calls,
            raw={"role": "assistant", "content": "", "_gemini_parts": parts},
        )
