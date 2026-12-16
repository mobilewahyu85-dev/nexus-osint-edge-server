import requests

BASE_URL = "http://localhost:3001/v1/chat/completions"
API_KEY = "freellmapi-8505f9f3e55f58a8ed4772bdf68edab7359fc6044f556bdb"

def tanya_ai(prompt: str, system_prompt: str = "Jawab singkat, jelas, dan akurat.", model: str = "auto") -> str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
    }
    try:
        res = requests.post(BASE_URL, headers=headers, json=payload, timeout=60)
        res.raise_for_status()
        data = res.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"[Error LLM]: {e}"
