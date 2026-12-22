# Enterprise RAG Knowledge Assistant

Lexical retrieval using IDF-weighted overlap, citation IDs and abstention. A synthetic corpus of operational policies supplies extracts; no vector database, genuine corporate documents or professional model-performance claims. Run the CLI from the parent directory.

```bash
python -m rag.assistant "failed release rollback procedure"
python -m rag.assistant "unknown question about cooking"
```

Optional generation:
```bash
python -m rag.assistant "failed release rollback procedure" --external-draft
```

Set OPENAI_API_KEY and OPENAI_MODEL securely in your environment and use synthetic questions only. The query and chosen excerpts are sent to OpenAI Responses API; this can create charges. Store=false is requested but does not guarantee zero provider retention. The draft is separate, unverified, and never used to make an automatic decision. The deterministic result remains available if the model fails. Tests check retrieval, abstention, citation integrity, and mocked model I/O. Next: chunking, embeddings, tenant-access filtering, labeled evaluation set, quality/latency metrics and deployment with authorized data.
