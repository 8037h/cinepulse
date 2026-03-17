import json
from dataclasses import dataclass
from urllib.request import Request, urlopen


@dataclass
class OpenAIClient:
    api_key: str | None
    base_url: str
    model: str

    def summarize(self, prompt: str) -> str:
        if not self.api_key:
            return "未配置 OPENAI_API_KEY，无法生成总结。"

        body = {
            "model": self.model,
            "input": [
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "你是项目分析助手，请用中文给出简洁、结构化总结。",
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [{"type": "input_text", "text": prompt}],
                },
            ],
        }

        req = Request(
            f"{self.base_url}/responses",
            method="POST",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        with urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            return payload.get("output_text", "总结生成失败。")
