from fastapi.testclient import TestClient

from app.generator import enrich_lead, score_fit
from app.llm import generate_email
from app.main import app

client = TestClient(app)

LEAD = {
    "name": "Jordan Lee",
    "company": "Acme Analytics",
    "role": "VP Engineering",
    "industry": "B2B SaaS",
    "company_size": "50-200",
    "recent_news": "Series B funding",
    "tech_stack": "Python, Kubernetes",
}

ICP = {
    "product_name": "ShipKit",
    "value_prop": "we cut CI/CD toil for platform teams",
    "pain_point": "slow releases blocking product bets",
    "target_role": "engineering leaders",
    "industry": "saas",
    "company_size": "50-200",
    "keywords": ["kubernetes", "python", "funding"],
    "proof_point": "a fintech cut lead time from 2 weeks to 3 days",
    "sender_name": "Sam",
}


def test_fit_scores_keywords():
    out = score_fit(LEAD, ICP)
    assert out["fit_score"] >= 0.5
    assert out["reasons"]


def test_stub_email_personalizes():
    email = generate_email(LEAD, ICP, tone="casual")
    assert "Jordan" in email["body"]
    assert "Acme Analytics" in email["body"]
    assert email["mode"] == "stub"
    assert "answer" not in email["body"].lower()


def test_api_generate():
    r = client.post("/generate", json={"lead": LEAD, "icp": ICP, "tone": "professional"})
    assert r.status_code == 200
    data = r.json()
    assert data["email"]["subject"]
    assert data["fit"]["fit_score"] > 0
    assert "Jordan" in data["email"]["body"]


def test_enrich_adds_hook():
    lead = dict(LEAD)
    lead.pop("hook", None)
    out = enrich_lead(lead, ICP)
    assert out.get("hook")
