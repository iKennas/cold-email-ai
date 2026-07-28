"""Offline LLM stub — template fill when no API key is set."""

import os


def generate_email(lead: dict, icp: dict, tone: str = "professional") -> dict:
    """Return subject + body. Uses OpenAI only when OPENAI_API_KEY is present."""
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return _openai_generate(lead, icp, tone, key)
    return _stub_generate(lead, icp, tone)


def _stub_generate(lead: dict, icp: dict, tone: str) -> dict:
    name = lead.get("name", "there").split()[0]
    company = lead.get("company", "your team")
    role = lead.get("role", "leader")
    hook = lead.get("hook") or f"your work on {lead.get('recent_news', 'scaling the product')}"
    pain = icp.get("pain_point", "manual ops eating engineering time")
    offer = icp.get("value_prop", "we help teams ship faster with less toil")
    proof = icp.get("proof_point", "a similar team cut deploy time by 40%")

    opener = {
        "professional": f"Hi {name},",
        "casual": f"Hey {name} —",
        "direct": f"{name},",
    }.get(tone, f"Hi {name},")

    body = (
        f"{opener}\n\n"
        f"I noticed {hook} at {company} — congrats on the momentum.\n\n"
        f"Most {icp.get('target_role', 'engineering leaders')} I talk to are wrestling with "
        f"{pain}. {offer.capitalize()} — {proof}.\n\n"
        f"Worth a 15-minute chat next week to see if there's a fit for {role}?\n\n"
        f"Cheers,\n"
        f"{icp.get('sender_name', 'Alex')}"
    )
    subject = f"{company} + {icp.get('product_name', 'quick idea')}"
    return {
        "subject": subject,
        "body": body,
        "mode": "stub",
        "personalization_tokens": {
            "name": name,
            "company": company,
            "hook": hook,
            "pain": pain,
        },
    }


def _openai_generate(lead: dict, icp: dict, tone: str, api_key: str) -> dict:
    import httpx

    prompt = (
        f"Write a short cold email.\nLead: {lead}\nICP: {icp}\nTone: {tone}\n"
        "Return JSON with subject and body only."
    )
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("CHAT_MODEL", "gpt-4o-mini")
    resp = httpx.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=60,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    return {"subject": "Generated", "body": content, "mode": "openai"}
