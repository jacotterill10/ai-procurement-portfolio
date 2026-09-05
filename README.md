# AI Procurement Assurance — portfolio project

Two separate implementations in one repository:

| Folder | Purpose | Runtime |
| --- | --- | --- |
| `docs/` | Interactive GitHub Pages portfolio prototype | HTML, CSS and JavaScript in the browser |
| `local-app/` | Original full local application | Python 3.9+, SQLite; optional server-side API adapter |
| `tests/` | Browser-engine regression and compatibility checks | Node.js, no extra packages |

The static prototype does not call an AI model, request API credentials, run Python or contact the Python application. Its completed example contains previously generated AI-assisted findings over fictional data. Readiness logic, quotation validation, pack fingerprints, review workflow and exports run in the browser.

## Publish on GitHub Pages

1. Create a new repository, for example `ai-procurement-assurance`.
2. Extract this ZIP. Upload the **contents** of `ai-procurement-portfolio` to the repository root. The repository should show `README.md`, `docs`, `local-app` and `tests` immediately. Do not upload only the ZIP or nest everything inside an extra enclosing folder.
3. Commit the files to `main`.
4. Open **Settings → Pages**.
5. Under **Build and deployment**, choose **Deploy from a branch**.
6. Choose branch **main**, folder **/docs**, then **Save**.
7. Wait for the Pages deployment to finish. Open the URL GitHub displays in Settings → Pages.

The expected project URL is `https://YOUR-USERNAME.github.io/ai-procurement-assurance/` if you use that repository name. Nothing has been uploaded or published automatically by this deliverable.

There is no scheduled custom GitHub Actions workflow. GitHub still performs its normal Pages deployment when the publishing source changes. `docs/.nojekyll` avoids Jekyll processing; this app needs no build step. All page asset paths are relative, so repository subpaths work.

GitHub's instructions: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

Only fictional/public material is included. In a public repository, the local application source is also publicly readable, even though Pages serves only `docs`. Never add actual evidence, runtime databases or credentials to the repository. `.gitignore` excludes local databases and `.env` files for git-based uploads, but it does not prevent manually uploading files through the web interface.

## Try the prototype

Open the hosted page and click **Explore completed example**. It opens the saved AI-assisted assessment without calling any model. The working pack is left unchanged.

Next:
1. Review the intended use and three fictional documents.
2. Open **Requirements checklist**. Check applicability and leave answers unknown when you do not know. Definitions are prepared once and reused.
3. Run the readiness check to see what the declared answers support. A yes is only a claim, not verified evidence.
4. Inspect quotes in the completed example. Review and accept/challenge findings; record a defer, reject or conditional approval recommendation.
5. Export pack JSON and assessment JSON as backups. **Open report** creates a print-friendly report in a new tab; allow that tab if your browser blocks it.

For a local static preview, run `python3 -m http.server 8000 --directory docs` from this repository and open http://localhost:8000. This is only a static file server, not the Python assessment backend. The hosted prototype needs no Python installation. Use a modern browser with Web Crypto and structuredClone support.

## What does the Requirements tab mean?

It is the assessor's assessment baseline, not a supplier questionnaire to complete from scratch.

| Field | Who prepares it? | Per-purchase work |
| --- | --- | --- |
| Title, type, source and requirement text | Assessor / policy or control owner | Usually reuse as-is |
| Applicability | Assessor, with relevant specialists | Confirm applies, unknown or not applicable |
| Declared answer | Based on what is currently known | Yes/no/unknown; unknown is acceptable |
| Notes | Assessor | Optional except when explaining a not-applicable decision |

There is no requirement to fill every blank with invented information. The app requires a product name, valid pack structure, at least one document and requirement, and an explanation for exclusions. Quality of assurance still depends on the actual scope and evidence supplied. The fictional ten-check starter is not exhaustive and is not an employer policy set or legal register.

## Use actual AI through your chat

1. Prepare the pack.
2. Click **Export AI assessment prompt**.
3. Give that text file to your existing AI chat and request the specified JSON as a downloadable file.
4. Keep the pack unchanged and import that findings JSON under **Analyse & review**.

The prototype checks one finding per requirement, exact quotations, valid source IDs and the pack's SHA-256. It blocks attempts to resolve unknown regulatory applicability or exclude applicable requirements. Those checks do not prove the interpretation is correct.

The browser canonical pack representation matches the Python version for the application's string-based pack schema, so the earlier `procurement-findings.json` works with its unchanged original pack. AI output provenance is user-declared; this website does not verify which model wrote an imported file.

## Saving, limits and privacy

- Draft edits autosave to browser localStorage when available. Invalid/incomplete drafts may not restore; export important work.
- Up to 30 assessments can be retained per browser/site path. Export records before clearing history.
- Storage is not shared across users/devices and is not written to GitHub. Clearing browser data deletes it. No encrypted or tamper-proof audit store is provided.
- A Reset working pack button restores the starter while retaining saved assessments. A separate confirmation is required to clear assessment history.
- If storage is blocked or full, saves may fail; the app reports this. Use export as backup.
- The application makes no external network or paid model calls. Loading the hosted page itself still contacts GitHub Pages in the normal way.
- It is a public portfolio prototype: use only fictional/public evidence. Client-side validation and reviewer names are demonstrative, not trusted multi-user authorisation.
- Import supports UTF-8 TXT/Markdown excerpts, pack JSON and findings JSON. No PDF/DOCX extraction is implemented.
- Limits: 40 documents, 50 requirements, 30,000 characters per evidence text, total pack up to 180 KB.

## Run the separate Python application

Open Terminal inside `local-app` and run `python3 app.py`. Open http://127.0.0.1:8766. See `local-app/README.md` for its features and optional API instructions. This is the previous application, preserved separately; the Pages prototype's simpler checklist and browser autosave are not changes to that backend.

## Validation

Run `node tests/pages.test.cjs`. It checks Python-compatible hashes using the existing generated findings, quote validation, scope restrictions, baseline outcomes, review gates, relative asset references, direct DOM bindings and absence of network/model calls in the static engine. Run `python3 -m unittest discover -s tests -v` from `local-app` for its separate tests.

Browser visual/end-to-end testing was not performed. The GitHub deployment must be verified after you publish it.
