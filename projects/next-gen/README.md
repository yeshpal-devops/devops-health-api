# Next-generation FDE & AI engineering portfolio

Three local-first labs using synthetic data and Python standard library:

- [Enterprise RAG knowledge assistant](rag/)
- [Cloud security operations analyst](cloud_secops/)
- [Enterprise AI agent policy gateway](agent_gateway/)

Run from this directory:
```bash
python -m unittest discover -s tests -v
python -m rag.assistant "how do we review a failed release?"
python -m cloud_secops.analyze cloud_secops/sample-events.json
python -m agent_gateway.demo
```

Optional OpenAI Responses API drafts are explicitly opt-in, enabled only with locally supplied environment variables. Tests mock the HTTP interface; no external calls, real data, infrastructure actions or live deployment were performed. No generated output is automatically trusted or executed.

Run the offline test suite from this directory using `bash run-tests.sh`.
