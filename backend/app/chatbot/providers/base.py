from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import httpx


@dataclass
class ProviderResult:
    text: str = ""
    calls: list[dict] = field(default_factory=list)
    raw: dict = field(default_factory=dict)


class Provider(ABC):
    def __init__(self, config):
        self.config = config

    @abstractmethod
    def complete(self, messages: list[dict], tools: list[dict]) -> ProviderResult:
        raise NotImplementedError

    def post(self, url, headers, body):
        # Retry a transient server error once; no unbounded retries.
        with httpx.Client(timeout=self.config.chatbot_timeout_seconds) as client:
            for attempt in range(2):
                response = client.post(url, headers=headers, json=body)
                if response.status_code < 500 or attempt == 1:
                    response.raise_for_status()
                    return response.json()
