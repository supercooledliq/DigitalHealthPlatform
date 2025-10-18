# backend/ollama_client.py
import requests
import os
import json

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "gemma")  # change if your model name differs

def generate_recommendation(patient_profile: dict, prediction: dict, max_tokens: int = 300):
    """
    Calls local Ollama (HTTP). If fails, return a fallback text.
    Request body shape may depend on Ollama version; adjust accordingly.
    """
    prompt = f"""
You are a helpful medical assistant. Given this patient profile and prediction, write 3 concise, safe lifestyle recommendations.
Patient: {json.dumps(patient_profile)}
Prediction: {json.dumps(prediction)}
Keep tone compassionate and actionable.
"""
    # Attempt HTTP call
    try:
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": 0.2,
            "top_p": 0.9
        }
        resp = requests.post(OLLAMA_URL, json=payload, timeout=8)
        if resp.status_code == 200:
            data = resp.json()
            # many Ollama variants return {"text": "..."} or {"output": ...}
            if isinstance(data, dict):
                return data.get("text") or data.get("output") or json.dumps(data)
            return str(data)
        else:
            return f"(LLM unavailable: status {resp.status_code})"
    except Exception as e:
        # fallback
        return (
            "Unable to contact local recommendation engine. "
            "General advice: follow a balanced low-sodium diet, exercise 30 minutes daily, "
            "monitor blood pressure and blood glucose regularly, and consult a physician."
        )
