# AI-assisted Cloud Security Operations Analyst

Offline correlation of sanitized synthetic identity, policy and storage events by principal and 15-minute window. Multi-signal cases receive an explainable candidate-review priority, evidence IDs and investigation suggestions. This is not a detection product, confirmation of compromise, an incident report, or a replacement for Sentinel and Defender.

```bash
python -m cloud_secops.analyze cloud_secops/sample-events.json
python -m cloud_secops.analyze cloud_secops/sample-events.json --external-draft
```

By default no API key, cloud access or network request. The optional draft sends only case summaries from the synthetic demo to the OpenAI Responses API, using explicit opt-in; costs may apply, and no zero-retention guarantee is made. Never run with real customer telemetry without authorization and data review. The generated draft is unverified. No actions or remediation are executed.

Next: permission-scoped Defender/Sentinel integration, data schema validation, evidence retention, deduplication across subscriptions, false-positive review, threat-model, incident response approvals, and quality evaluation with labeled synthetic and authorized data.
