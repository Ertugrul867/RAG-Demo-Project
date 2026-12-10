# Retrieval-Augmented Generation (RAG)

**English** | [Nederlands](README.nl.md)

This project is part of my AI engineering portfolio.

[![tests](https://github.com/Ertugrul867/enterprise-ai-knowledge-system/actions/workflows/test.yml/badge.svg)](https://github.com/Ertugrul867/enterprise-ai-knowledge-system/actions/workflows/test.yml)

## What does it do?

You upload your own documents and ask a question about them. The app searches the documents and gives an answer. Every answer shows where the information comes from, so you can check it yourself.

RAG means: first search the documents, then write the answer with that information.

After the answer, the app can prepare an action, for example a reply to a customer. A person checks this action and approves or rejects it. Nothing is sent automatically.

## What can it do?

- **Upload documents.** PDF, TXT, Markdown, CSV and email files (EML).
- **Search.** The documents are split into small pieces. The app finds the pieces that fit your question best.
- **Two modes.**
  - *Demo mode:* free and without an API key. The app shows the best pieces of text from your documents.
  - *AI mode:* with your own OpenAI API key. The AI writes an answer with the found pieces. The search also understands meaning, not only the same words.
- **Sources are checked.** The app checks if every source in the answer really exists. If not, the app does not give an answer.
- **A person decides.** You can edit, approve or reject a proposed action. An approved action can be saved as a JSON file.
- **Measure the quality.** A small test checks if the search finds the right pieces.

## How does it work?

```mermaid
flowchart LR
    A[Upload documents] --> B[Split into pieces]
    B --> C[Search]
    C --> D[Write an answer]
    D --> E[Check the sources]
    E --> F[Propose an action]
    F --> G{A person checks}
    G -->|Approve| H[Save as JSON]
    G -->|Reject| I[Nothing happens]
```

## How do I start it?

You need Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Click **Load demo data** and then **Retrieve answer**.

For AI mode, choose AI mode in the app and fill in your own OpenAI API key. The app does not save your key.

Run the tests:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## Files

```
main.py       the server and the API
core.py       reading files, searching, writing answers and measuring
static/       the web page
examples/     an example of an approved action
tests/        the tests
```

## Limits

This is a demo, not a finished product.

- Your documents are only kept while the page is open. After a refresh, they are gone.
- There is no login. Approving in the browser is not a real signature.
- Scanned PDFs (pictures of text) cannot be read.
- The app is not connected to real systems like email or a CRM.
- Do not use it for secret documents.
