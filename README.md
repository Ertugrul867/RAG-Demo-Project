# KnowledgeOps — Enterprise AI Knowledge & Automation System

A cloud-ready portfolio prototype for document question answering, evidence review and human-in-the-loop business workflows. No database, Docker, self-managed infrastructure or local LLM required. The application is stateless: document passages and review history live in the active browser session, and requests are processed by a Python API.

## Features

- Upload PDF (text-based), TXT, Markdown, CSV and plain-text EML files with page/source metadata.
- Chunk documents and retrieve relevant passages with TF-IDF cosine similarity.
- Optional hybrid retrieval (lexical + hosted OpenAI embeddings) and source-grounded generation using the Responses API.
- Check generated citation IDs and abstain if a response cannot be validated. This is citation validation, not factual entailment verification.
- Prepare, edit, approve or reject action proposals, then export approved JSON for manual integration. Nothing is sent or executed automatically.
- Measure Recall@k and mean reciprocal rank on four labeled synthetic examples.
- View temporary session activity and reset the workspace.

## Architecture

```mermaid
flowchart LR
    A[Browser workspace] --> B[FastAPI document extraction]
    B --> C[Session-scoped passages]
    C --> D[Lexical or hybrid retrieval]
    E[Hosted embedding API] --> D
    D --> F[Extractive demo or hosted LLM]
    F --> G[Citation ID validation]
    G --> H[Evidence review]
    H --> I[Editable action proposal]
    I --> J{Human review}
    J -->|Approve| K[JSON export]
    J -->|Reject| L[No action]
```

In AI mode, retrieval uses a weighted score: 35% lexical cosine similarity and 65% nonnegative embedding cosine similarity. These weights and thresholds are illustrative, not tuned on a representative corpus. The embeddings are recomputed per query to avoid persistent storage; a production system should optimize cost and latency.

## Run the application

Python 3.11+ (CI uses 3.12). For local development only:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open <http://127.0.0.1:8000>. Select **Load demo data** and then **Retrieve answer**. The free demo returns verbatim passages; it does not call an LLM or require an API key. For generative answers, select AI mode and supply your own OpenAI API key on a trusted instance. Provider usage is billed separately. The default models are `gpt-4.1-mini` and `text-embedding-3-small`; override using `OPENAI_MODEL` and `OPENAI_EMBEDDING_MODEL` environment variables if needed. No key is committed or stored by the application.

### Quick demo check

Load the synthetic demo documents, ask a question about a policy, and compare the retrieved passages with the source document before reviewing an action proposal.

## Hosted deployment

This application uses standard FastAPI/ASGI and may be deployed to a managed Python web service supporting FastAPI. Use `pip install -r requirements.txt` as the build command and `uvicorn main:app --host 0.0.0.0 --port $PORT` as the start command where the platform supports this convention. The platform supplies the runtime; you do not need to operate a server or configure Docker. Use HTTPS. Deployment has not been performed or verified. Do not expose the prototype to confidential documents or untrusted public traffic without additional security controls.

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /` | Web application |
| `GET /api/demo` | Synthetic demo corpus |
| `POST /api/index` | Multipart file extraction and chunking |
| `POST /api/ask` | Stateless retrieval and optional generation |
| `GET /api/evaluate?k=3` | Labeled lexical retrieval benchmark |
| `GET /docs` | Interactive OpenAPI documentation |

## Test and evaluation

```bash
pip install -r requirements-dev.txt
python -m pytest -q
node --check static/app.js  # optional, requires Node.js
```

The tests cover retrieval, chunking, text/email ingestion, source-ID validation using mocked AI responses, API errors and the demo benchmark. GitHub Actions configuration is included. Live model calls and browser automation are not tested by this suite. The small synthetic retrieval benchmark is a regression check, not a measure of production quality or answer correctness.

## Automation handoff

The approved export is a portable JSON action proposal. `examples/approved-action.json` demonstrates the format. A managed automation platform such as n8n Cloud can ingest it manually. Treat the export as untrusted input: independently authenticate approvers and validate payloads before triggering real actions. The prototype does not connect to a live CRM, email account or n8n webhook.

## Security and scope

- Request limits: up to eight documents, 5 MB combined and 100 passages; PDF pages are bounded. Host-level request-size/rate limits and malicious file scanning remain required for production.
- Uploaded content is untrusted. Prompt instructions tell the LLM not to follow embedded commands; this does not guarantee prompt-injection resistance. The model has no execution tools.
- No database or application-level persistent history. Temporary upload handling, provider processing and hosting infrastructure may still retain data or metadata. In AI mode, all indexed passages and the query go to the embedding provider, and selected passages go to generation. `store=False` is requested for generation; it does not guarantee zero provider retention.
- Browser approval is a demo interaction, not authentication, authorization, a signed approval or an immutable audit log. Data is lost when the page is refreshed or reset. Do not use for real business approvals as-is.
- No OCR for scanned PDFs, attachment extraction, enterprise SSO/RBAC, multi-user access, rate limiting, robust retrieval calibration or real external integrations. These are possible future improvements.

## Project layout

```
main.py                 FastAPI endpoints and request validation
core.py                 extraction, retrieval, generation, evaluation
static/                 responsive web interface and workflow state
examples/               example action export
tests/                  unit and API integration tests
.github/workflows/      continuous integration
```

## References

- [OpenAI API documentation](https://platform.openai.com/docs)
- [FastAPI documentation](https://fastapi.tiangolo.com/)

Portfolio prototype; no claims of enterprise production readiness.
