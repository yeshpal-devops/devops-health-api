# Enterprise AI Agent Gateway with governance

A deterministic policy broker for proposed AI tool calls. It receives a trusted application-supplied identity context, validates a strict tool allowlist and exact argument contracts, restricts objects to the caller's tenant, enforces role-based access and a small in-memory request limit, and records decision metadata without tool payloads. Only synthetic read operations are implemented. Any change request returns review_required and never executes.

```bash
python -m agent_gateway.demo
```

The demo constructs identities locally. This is NOT authentication, a public API service, durable audit logging or a production boundary. A real gateway must verify signed identities, bind model calls to server-side permissions, deny unexpected tools, use durable distributed rate limits, sanitize outputs, implement approval policy, retain audit records appropriately and test tenant isolation. No privileged keys, secrets, cloud tools or live actions.
