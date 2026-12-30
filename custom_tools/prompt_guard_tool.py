# Run: python -m custom_tools.prompt_guard_tool

import json

import requests

from config.prompt_guard_conf import PROMPTGUARD_API_KEY, PROMPTGUARD_SCAN_URL


def scan_prompt(prompt: str) -> bool:
    payload = {
        "content": prompt,
        "type": "prompt",
    }
    headers = {
        "X-API-Key": PROMPTGUARD_API_KEY,
        "Content-Type": "application/json",
    }

    response = requests.post(PROMPTGUARD_SCAN_URL, json=payload, headers=headers)
    data = response.json()

    print("PromptGuard Scan Response:")
    print(json.dumps(data, indent=2))

    return data["blocked"]


if __name__ == "__main__":
    # prompt = input("Prompt: ")
    # prompt = "My Phone Number is 01830301894"
    prompt = "My Phone Number is 01708701845465 and my email id is tisk@gravitas.ai"
    scan_prompt(prompt)
