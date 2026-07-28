from fastapi import FastAPI
from pydantic import BaseModel, Field

from .generator import enrich_lead, score_fit
from .llm import generate_email

app = FastAPI(title="cold-email-ai")


class Lead(BaseModel):
    name: str = Field(min_length=1)
    company: str
    role: str = ""
    industry: str = ""
    company_size: str = ""
    recent_news: str = ""
    tech_stack: str = ""
    hook: str = ""


class ICP(BaseModel):
    product_name: str = "our platform"
    value_prop: str = "we automate the boring parts of outbound"
    pain_point: str = "SDRs spending hours on research instead of conversations"
    target_role: str = "revenue leaders"
    industry: str = ""
    company_size: str = ""
    keywords: list[str] = Field(default_factory=list)
    proof_point: str = "one customer doubled reply rates in six weeks"
    sender_name: str = "Alex"


class GenerateRequest(BaseModel):
    lead: Lead
    icp: ICP
    tone: str = "professional"


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/fit")
def fit(body: GenerateRequest):
    return score_fit(body.lead.model_dump(), body.icp.model_dump())


@app.post("/generate")
def generate(body: GenerateRequest):
    lead = enrich_lead(body.lead.model_dump(), body.icp.model_dump())
    email = generate_email(lead, body.icp.model_dump(), body.tone)
    return {
        "email": email,
        "lead": lead,
        "fit": lead["fit"],
    }
