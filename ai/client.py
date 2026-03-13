from groq import Groq
import json
from config import Config
from models.db import db, AILog


class AIClient:
    def __init__(self):
        self._client = Groq(api_key=Config.GROQ_API_KEY)
        self.model_name = Config.AI_MODEL
        self.max_tokens = Config.AI_MAX_TOKENS

    def complete(self, prompt: str, system: str, module: str) -> dict:
        log = AILog(
            module=module,
            prompt=f"[SYSTEM]\n{system}\n\n[USER]\n{prompt}",
            response="",
            model_used=self.model_name,
            success=False
        )

        try:
            response = self._client.chat.completions.create(
                model=self.model_name,
                max_tokens=self.max_tokens,
                temperature=0.3,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = response.choices[0].message.content
            tokens = response.usage.total_tokens

            log.response = response_text
            log.tokens_used = tokens
            log.success = True
            db.session.add(log)
            db.session.commit()

            return {
                "text": response_text,
                "tokens": tokens,
                "success": True,
                "error": None,
                "prompt": f"[SYSTEM]\n{system}\n\n[USER]\n{prompt}"
            }

        except Exception as e:
            log.error_message = str(e)
            db.session.add(log)
            db.session.commit()
            return {"text": "", "tokens": 0, "success": False, "error": str(e), "prompt": ""}

    def parse_json_response(self, text: str) -> dict | None:
        try:
            clean = text.strip()
            if clean.startswith("```"):
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            return json.loads(clean.strip())
        except (json.JSONDecodeError, IndexError):
            return None


ai_client = AIClient()