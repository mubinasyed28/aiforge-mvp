import os
import requests
import json

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"


def call_remote_model(prompt: str, max_tokens=512) -> str:
    if not GEMINI_API_KEY:
        return "ERROR: Gemini API key missing"

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GEMINI_API_KEY
    }

    payload = {
        "contents": [
            {
                "parts": [
                    { "text": prompt }
                ]
            }
        ],
        "generationConfig": {
            "maxOutputTokens": max_tokens
        }
    }

    try:
        resp = requests.post(
            GEMINI_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        resp.raise_for_status()

        data = resp.json()

        # RESPONSE STRUCTURE:
        # data["candidates"][0]["content"]["parts"][0]["text"]

        return data["candidates"][0]["content"]["parts"][0]["text"]

    except Exception as e:
        return f"REMOTE_MODEL_ERROR: {str(e)}"


def generate(prompt: str, max_tokens=512) -> str:
    return call_remote_model(prompt, max_tokens)
