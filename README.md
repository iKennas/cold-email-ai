# cold-email-ai

Turn a lead record + your ICP into a personalized cold email. Works **offline** with a
template stub — drop in `OPENAI_API_KEY` when you want real LLM polish.

I built this to stop rewriting the same outbound skeleton for every prospect.

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API

| Endpoint | Body | Returns |
|----------|------|---------|
| `POST /generate` | `{ lead, icp, tone? }` | subject, body, fit score |
| `POST /fit` | same | ICP match score + reasons |

Example:

```bash
curl -s localhost:8000/generate -H 'content-type: application/json' -d '{
  "lead": {"name":"Jordan Lee","company":"Acme","role":"VP Eng","recent_news":"Series B"},
  "icp": {"product_name":"ShipKit","keywords":["series","eng"]}
}'
```

## Layout

```
app/llm.py        stub + optional OpenAI path
app/generator.py  ICP fit scoring
```

## Tests

```bash
pip install -r requirements.txt pytest httpx
pytest -q
```

## License

MIT — see [LICENSE](LICENSE).
