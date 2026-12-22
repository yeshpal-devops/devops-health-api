# Incident Triage Assistant — Forward Deployed Engineering Lab

A local-first, full-stack reference application for an IT operations team. It receives an incident description, retrieves curated runbook evidence, presents non-destructive diagnostic suggestions and records a human review decision in SQLite. It can optionally request a **draft** summary from the OpenAI Responses API; it never executes infrastructure changes. All bundled runbooks, scenarios and examples are synthetic.

## Customer brief

**Problem:** An engineering team needs consistent first-pass classification and evidence-backed troubleshooting before escalating cloud incidents.

**Acceptance criteria:**
- A known incident produces relevant runbook citations.
- An unfamiliar request abstains instead of inventing a diagnosis.
- Suggestions are read-only and require human validation.
- Each reviewed triage record has an immutable identifier and review disposition; duplicate reviews are rejected.
- The service runs locally without a cloud account or API key.
- The optional LLM draft is separate from the deterministic evidence; API failure does not erase the retrieval result.

## Architecture

```mermaid
flowchart LR
  U[Browser UI] --> A[Python HTTP API]
  A --> R[Keyword retrieval]
  R --> B[Synthetic runbook corpus]
  A --> S[(SQLite audit trail)]
  R -. opt-in .-> M[OpenAI Responses API]
  U --> H[Human review]
  H --> S
```

## Run locally

Requires Python 3.10+; no third-party dependencies.

```bash
cd projects/incident-triage-assistant
python -m unittest discover -s tests -v
python app.py --port 8081
```

Open http://127.0.0.1:8081 in a browser. Try "AKS pod CrashLoopBackOff with OOMKilled" or "Application Gateway 502 unhealthy backend". Review a record as accepted or rejected. Acceptance records your decision; it does not execute an action.

The default server binds only to loopback, has no authentication, and is intended for one local operator. **Do not expose it to a network or use real customer logs.** The local database contains submitted descriptions, evidence identifiers and review decisions. Delete the local demo database when no longer needed.

## Optional LLM draft (explicit opt-in)

The default is deterministic retrieval without a model. To explore a live integration, set OPENAI_API_KEY and OPENAI_MODEL in your environment using approved secret handling, then run:

```bash
python app.py --enable-llm
```

Select "Request external AI draft" for a synthetic incident only. The selected synthetic runbooks and description are sent to the OpenAI Responses API. The request uses `store: false`, supplies no tools and has a timeout. This does not guarantee provider-side zero retention. External requests may incur costs. No key is passed to the frontend or database. Treat model text as untrusted, never as verified evidence.

The adapter is optional, and its response handling is unit-tested with a mocked HTTP response. No external model call was made as part of this project.

## API contract

| Method | Path | Behavior |
|---|---|---|
| GET | / | Local UI |
| GET | /health | Status and external-draft configuration |
| POST | /api/triage | JSON: description, optional use_llm; returns evidence, steps, ID |
| POST | /api/review | JSON: id, decision (accepted/rejected); single review only |

## Evaluation and production path

The automated tests cover relevant retrieval, abstention, deterministic citations, review transaction behavior, request validation and simulated external response parsing. These are small synthetic tests, not a model quality benchmark.

For real customer deployment, add identity-aware authentication, tenant isolation, RBAC, approved data handling, rate limiting, richer evaluation datasets, vector search, telemetry, service SLOs, security review, retention policies, and UAT. Map specific customer requirements to measured acceptance criteria; never assume the local lab is production-ready.

Reference: [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create).
