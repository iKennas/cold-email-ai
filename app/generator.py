"""Match lead signals to ICP angles for stronger personalization."""

def score_fit(lead: dict, icp: dict) -> dict:
    score = 0.0
    reasons = []

    target_industry = icp.get("industry", "").lower()
    lead_industry = (lead.get("industry") or "").lower()
    if target_industry and lead_industry and target_industry in lead_industry:
        score += 0.35
        reasons.append(f"industry match ({lead_industry})")

    target_size = icp.get("company_size", "")
    lead_size = lead.get("company_size", "")
    if target_size and lead_size and target_size == lead_size:
        score += 0.25
        reasons.append(f"size band ({lead_size})")

    keywords = [k.lower() for k in icp.get("keywords", [])]
    blob = " ".join(
        str(lead.get(k, "")) for k in ("role", "recent_news", "tech_stack", "hook")
    ).lower()
    hits = [k for k in keywords if k in blob]
    if hits:
        score += min(0.4, 0.1 * len(hits))
        reasons.append(f"keyword hits: {', '.join(hits)}")

    return {
        "fit_score": round(min(1.0, score), 2),
        "reasons": reasons or ["generic outreach — add more lead context"],
    }


def enrich_lead(lead: dict, icp: dict) -> dict:
    out = dict(lead)
    if not out.get("hook") and out.get("recent_news"):
        out["hook"] = f"the news about {out['recent_news']}"
    fit = score_fit(out, icp)
    out["fit"] = fit
    return out
