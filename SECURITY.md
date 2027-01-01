# Security and usage boundaries

This is a personal portfolio prototype, not a production or multi-user assurance platform.

## Safe use

- Use fictional or public evidence only. Do not commit supplier documents, employer policies, personal information, exported assessment packs, runtime databases or credentials.
- Run the Python application on localhost only. Do not expose it to a shared network or the public internet.
- Keep API credentials in the process environment. Never include them in the demo, repository, exported assessments or browser.
- The browser demo stores data locally in browser storage and does not call a model API. The local SQLite database and browser storage are not encrypted or tamper-proof by the application.
- The optional hosted-model adapter transmits the complete assessment pack to OpenAI after explicit user confirmation. Review provider data handling and costs before enabling it. Use only authorised data.

## Model and control boundaries

Supplier documents are untrusted input. Model instructions, structured response validation, exact-quote checking and pack fingerprinting reduce some risks but do not guarantee model accuracy, prevent all prompt injection, or prove evidence provenance.

The model cannot record an approval; human review is required for a conditional approval recommendation. Locally entered reviewer names are not verified enterprise identities. Reports are draft decision-support records, not legal determinations or binding approvals.

## Reporting issues

Report suspected vulnerabilities privately to the repository owner where possible. Do not include credentials, private evidence or sensitive exploit details in public issues. If a secret is accidentally committed, revoke or rotate it promptly and review historical exposure; ignoring it or deleting the current file alone is not sufficient.

## Production considerations

Organisational authentication and RBAC, encrypted storage, controlled evidence retention, audit integrity, threat modelling, dependency review, model evaluations and independent security testing would be required before production use.
