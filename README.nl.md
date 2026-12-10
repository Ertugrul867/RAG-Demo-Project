# Retrieval-Augmented Generation (RAG)

[English](README.md) | **Nederlands**

Dit project hoort bij mijn AI-portfolio.

[![tests](https://github.com/Ertugrul867/enterprise-ai-knowledge-system/actions/workflows/test.yml/badge.svg)](https://github.com/Ertugrul867/enterprise-ai-knowledge-system/actions/workflows/test.yml)

## Wat doet het?

Je uploadt je eigen documenten en stelt er een vraag over. De app doorzoekt de documenten en geeft een antwoord. Bij elk antwoord zie je waar de informatie vandaan komt, zodat je het zelf kunt controleren.

RAG betekent: eerst in de documenten zoeken, dan met die informatie het antwoord schrijven.

Na het antwoord kan de app een actie voorbereiden, bijvoorbeeld een antwoord aan een klant. Een mens controleert die actie en keurt hem goed of af. Er wordt niets automatisch verstuurd.

## Wat kan het?

- **Documenten uploaden.** PDF, TXT, Markdown, CSV en e-mailbestanden (EML).
- **Zoeken.** De documenten worden in kleine stukken geknipt. De app vindt de stukken die het best bij je vraag passen.
- **Twee standen.**
  - *Demostand:* gratis en zonder API-sleutel. De app laat de beste stukken tekst uit je documenten zien.
  - *AI-stand:* met je eigen OpenAI API-sleutel. De AI schrijft een antwoord met de gevonden stukken. Het zoeken begrijpt dan ook betekenis, niet alleen dezelfde woorden.
- **Bronnen worden gecontroleerd.** De app kijkt of elke bron in het antwoord echt bestaat. Zo niet, dan geeft de app geen antwoord.
- **Een mens beslist.** Je kunt een voorgestelde actie aanpassen, goedkeuren of afwijzen. Een goedgekeurde actie kun je opslaan als JSON-bestand.
- **De kwaliteit meten.** Een kleine test controleert of het zoeken de juiste stukken vindt.

## Hoe werkt het?

```mermaid
flowchart LR
    A[Documenten uploaden] --> B[In stukken knippen]
    B --> C[Zoeken]
    C --> D[Antwoord schrijven]
    D --> E[Bronnen controleren]
    E --> F[Actie voorstellen]
    F --> G{Een mens controleert}
    G -->|Goedkeuren| H[Opslaan als JSON]
    G -->|Afwijzen| I[Er gebeurt niets]
```

## Hoe start ik het?

Je hebt Python 3.11 of nieuwer nodig.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Klik op **Load demo data** en daarna op **Retrieve answer**.

Voor de AI-stand kies je in de app voor AI mode en vul je je eigen OpenAI API-sleutel in. De app slaat je sleutel niet op.

De tests draaien:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## Bestanden

```
main.py       de server en de API
core.py       bestanden lezen, zoeken, antwoorden schrijven en meten
static/       de webpagina
examples/     een voorbeeld van een goedgekeurde actie
tests/        de tests
```

## Beperkingen

Dit is een demo, geen af product.

- Je documenten blijven alleen bewaard zolang de pagina open is. Na verversen zijn ze weg.
- Er is geen login. Goedkeuren in de browser is geen echte handtekening.
- Gescande PDF's (foto's van tekst) kunnen niet gelezen worden.
- De app is niet gekoppeld aan echte systemen zoals e-mail of een CRM.
- Gebruik het niet voor geheime documenten.
