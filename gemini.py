"""Small Gemini REST client with retry."""
import os
from pathlib import Path
import time
import requests
from dotenv import load_dotenv

# always read the .env next to this file, even over an old terminal value
load_dotenv(Path(__file__).with_name(".env"), override=True)

BASE = "https://generativelanguage.googleapis.com/v1beta/models/"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
EMBED = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")

class APIError(RuntimeError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status

# tried in order when a model is busy or unavailable
MODELS = list(dict.fromkeys([MODEL, "gemini-3.1-flash-lite", "gemini-3.5-flash"]))

def _post(path, body):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set. See the README.")
    for attempt in range(3):
        try:
            r = requests.post(BASE + path, json=body, headers={"x-goog-api-key": key}, timeout=60)
        except (requests.Timeout, requests.ConnectionError):
            raise APIError(503, "Could not reach Gemini in time. Check your internet and try again.")
        if r.status_code not in (429, 500, 503) or attempt == 2:
            break
        time.sleep(5 * (attempt + 1))  # free tier rate limits
    if not r.ok:
        raise APIError(r.status_code, f"Gemini API error {r.status_code}: {r.text[:300]}")
    return r.json()

def ask(prompt):
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    for i, model in enumerate(MODELS):
        try:
            data = _post(f"{model}:generateContent", body)
            break
        except APIError as e:
            if e.status not in (404, 429, 500, 503) or i == len(MODELS) - 1:
                raise
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise RuntimeError("The model returned an empty response. Try rephrasing.")
    return text

def embed(text):
    return _post(f"{EMBED}:embedContent", {"content": {"parts": [{"text": text}]}})["embedding"]["values"]
