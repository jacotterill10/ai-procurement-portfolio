# Architecture

The repository has two independent implementations of the same assurance workflow. The static demo is a public portfolio experience. The local workbench provides a Python HTTP API and SQLite persistence. Neither depends on the other at runtime.

## Browser demo

```mermaid
flowchart TD
    UI["Browser UI: docs/app.js"] --> E["Rules and validation: docs/engine.js"]
    S["Fictional example: docs/seed.js"] --> UI
    E --> B["Browser storage and exports"]
    UI --> P["Prompt export and findings import"]
```

The demo makes no model API requests. The saved example is pre-generated; the browser performs deterministic readiness checks, validates imported findings and records reviews locally.

## Local workbench

```mermaid
flowchart TD
    UI["Browser: local-app/dist"] --> API["Local HTTP server: app.py"]
    API --> E["Assessment engine: assessment.py"]
    API --> M["Optional model adapter: model.py"]
    M --> O["OpenAI Responses API"]
    M --> E
    API --> DB["SQLite: local-app/data/procurement.db"]
    API --> R["HTML report / JSON record"]
```

| Component | Responsibility |
|---|---|
| `app.py` | Loopback HTTP server, routes, request token, persistence and HTML report rendering |
| `assessment.py` | Pack schema, readiness rules, model instructions, finding validation, review and recommendation rules |
| `model.py` | Optional server-only model invocation and response parsing; validates findings before returning them |
| `dist/` | Local HTML, CSS and JavaScript frontend |
| `docs/engine.js` | Separate browser implementation of the assessment rules and validation |

## Data model

An assessment pack contains `intake`, `documents` and `requirements`. Findings reference requirement IDs and document IDs. The assessment record retains the pack snapshot, SHA-256 fingerprint, findings, review history and recorded decisions.

Readiness evaluates declared answers, without interpreting document meaning. Imported or connected model analysis proposes a finding for every requirement. The deterministic validator checks the fingerprint, structure, IDs, allowed statuses, exact quotations and applicability constraints. A human can accept or challenge findings; conditional approval requires acceptance of every finding and explicit conditions.

## Trust boundaries and trade-offs

- Model output and supplier documents are untrusted. Exact-quote checks constrain fabricated citations but cannot establish semantic truth.
- A pack fingerprint binds findings to the input snapshot; it is not a signature or tamper-proof audit mechanism.
- Browser state and the local database are editable. Reviewer names are self-entered.
- The local server checks the Host header and a per-launch request token for writes; no organisational authentication is implemented.
- Hosted model analysis is optional and requires explicit confirmation. No model tools or automatic approval actions are enabled.
- The project favours dependency-light, locally reproducible demonstrations over multi-user deployment.

See [security boundaries](SECURITY.md) and [local application instructions](local-app/README.md).
