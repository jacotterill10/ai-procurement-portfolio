# AI Procurement Assurance

An AI-assisted security assurance workbench for assessing proposed AI products against reusable control requirements, supplier evidence and scoped regulatory questions.

**[Launch the interactive demo](https://jacotterill10.github.io/ai-procurement-portfolio/)** — no installation, API key or model request required.

## Overview

The workbench separates supplier claims from verified evidence, identifies missing or conflicting evidence, and records human-reviewed procurement recommendations. It is a personal portfolio prototype; the example product, supplier and internal policies are fictional.

### Features

- Structured product intake, document evidence and reusable assessment requirements.
- Deterministic readiness checks that distinguish claims, gaps, missing evidence and unresolved applicability.
- AI-assisted analysis through prompt export and JSON import, or an optional server-side OpenAI adapter.
- Validation of finding schema, requirement IDs, exact source quotations and SHA-256 pack fingerprints.
- Human review, conditional approval recommendations, assessment history and report export.

## Two implementations

| | Browser demo | Local workbench |
|---|---|---|
| Runtime | HTML, CSS, JavaScript | Python 3.9+, SQLite, browser UI |
| Assessment | Rules, imported findings, saved fictional example | Rules, imported findings, optional direct OpenAI API |
| Storage | Browser localStorage | Local SQLite |
| Deployment | GitHub Pages (`docs/`) | Loopback only (`127.0.0.1`) |

The demo does not make model calls. The local application contains an optional OpenAI adapter; credentials are not required for the standard workflow. Claude or other chat models can be used via manual export/import, not a direct Claude API connection.

## Quick start

```bash
git clone https://github.com/jacotterill10/ai-procurement-portfolio.git
cd ai-procurement-portfolio/local-app
python3 app.py
```

Open http://127.0.0.1:8766. No additional Python packages are required. Stop the server with Ctrl+C. For direct model setup, see the [local application guide](local-app/README.md).

## Assessment workflow

1. Define the intended use, data, integrations and owner.
2. Add relevant evidence and confirm requirement applicability.
3. Run readiness checks or import AI-generated findings. The browser demo's **Explore completed example** opens a pre-generated fictional assessment.
4. Review supporting quotations and accept or challenge each finding.
5. Record a recommendation and export the report.

A positive supplier declaration is not proof of control effectiveness. A matching quotation is not proof of semantic correctness. Model output does not approve a purchase or establish regulatory compliance.

## Architecture

See [architecture and design decisions](ARCHITECTURE.md) for data flows, module responsibilities, validation and storage boundaries.

```text
docs/                   Public static application and example
local-app/              Python HTTP server, engine and model adapter
local-app/dist/         Local application frontend
local-app/tests/        Python regression tests
tests/                  Browser engine regression checks
```

## Tests

```bash
node tests/pages.test.cjs
cd local-app
python3 -m unittest discover -s tests -v
```

The tests check schema validation, quote matching, digest parity, review gates, scope restrictions and mocked model responses. They do not require API credentials or make paid model requests.

## Security and limitations

See [security policy and usage boundaries](SECURITY.md). Use fictional or public evidence only. The prototype is not a production multi-user GRC system: it has no organisational identity verification, signed audit records, automated legal applicability determination or live regulatory updates. PDF/DOCX extraction is not implemented.

The optional hosted model sends the assessment pack to the configured provider only when explicitly enabled and confirmed. Live paid inference has not been independently verified; adapter tests use mocked responses.
