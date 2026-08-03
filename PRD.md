# PRD: Churn
> One command. Every doc your project needs. Every question your interview demands.

**Version:** 0.5.0
**Status:** In Development
**License:** MIT (CLI is fully open source)
**Stack (built):** Python · Gemini / Groq / OpenAI · Git (clone/log)
**Stack (planned, not yet built):** FastAPI · Firebase · Razorpay

---

## 1. Problem Statement

Two problems, one tool:

**For interviews:** Developers struggle to articulate their own projects in interviews. Generic prep exists everywhere — but nothing reads *your* code and prepares *you* for questions about *your* project.

**For documentation:** Developers ship code but skip docs. PRDs, READMEs, architecture docs — all written manually, always outdated, always painful.

Churn solves both. Point it at a codebase — local or a GitHub URL, public or private — and get everything out.

---

## 2. Product Vision

A developer runs one command against a local project **or a GitHub repo URL** and gets either structured interview Q&A or complete project documentation, generated from their actual code.

**Tagline:** *"Your codebase. Your docs. Your interview. One command."*

---

## 3. Business Model — Open Core

Churn splits into two layers with two different economics:

| Layer | Who pays for AI calls | Cost to us | Price to user |
|---|---|---|---|
| **CLI** (open source, MIT) | User — their own Gemini/Groq/OpenAI key | ₹0, always | Free, unlimited |
| **Hosted API / website** (planned) | Us — our key on the backend | Per-request cost | Paid, tiered (Section 6) |

The CLI runs entirely on the user's machine and uses **their own** API key — Churn never touches billing for that path, so it's genuinely free forever with no artificial limits (only the user's own provider rate limits apply). The planned hosted REST API and website exist for people who don't want to get a key or install anything: Churn's own key runs on the backend, which costs money per request, so that layer is metered and monetized. This is the same open-core shape as GitLab, Supabase, n8n, etc. — the core tool is free and open, convenience/hosting is paid.

---

## 4. Core Commands (Built)

### `churn interview` — Interview Prep
```bash
churn interview ./my-project
churn interview https://github.com/owner/repo
churn interview ./my-project --level senior --questions 15
```
Generates level-wise interview Q&A from your codebase.

### `churn docs` — Documentation Generator
```bash
churn docs ./my-project
churn docs https://github.com/owner/repo
churn docs ./my-project --only readme,prd
```
Generates complete project documentation from your codebase:
```
churn-docs/
├── README.md
├── PRD.md
├── ARCHITECTURE.md
└── REPORT.pdf
```

### `churn doctor` — Project Health Check
```bash
churn doctor ./my-project
churn doctor https://github.com/owner/repo
```
Instant, no-AI health score: heuristic README/ARCHITECTURE quality scoring (length,
headings, keyword coverage) plus file-presence checks for LICENSE, Docker, CI/CD,
GitHub Actions, `.gitignore`, and tests. Outputs a weighted letter grade and concrete
fix recommendations. Meant to run right before an interview or before sharing a repo —
flags exactly what a reviewer would notice missing.

> **Scope note:** `doctor` checks what's *externally visible* about a repo — presence
> of docs, license, CI config, a tests folder. It does not audit code quality, security,
> or whether tests are actually meaningful — that deeper, code-level understanding is
> `churn interview`'s job, which reads the actual code and asks about logic, design
> decisions, and tradeoffs. `doctor` is a fast pre-check; `interview` is the deep one.

### `churn auth` — Provider & GitHub Credential Management
```bash
churn auth login [--provider gemini|groq|openai]
churn auth logout [--provider gemini|groq|openai]
churn auth status
churn auth github [--token TOKEN] [--logout]
```
Set, remove, or inspect stored AI provider keys and the GitHub token used for private-repo cloning.

### `churn config` — Local Configuration
```bash
churn config show
churn config set <key> <value>
churn config provider [gemini|groq|openai]
churn config open
```
View/edit non-secret config and switch the active AI provider.

### `churn update`
```bash
churn update
churn --update    # equivalent global flag
```
Checks PyPI for a newer version and self-updates.

---

## 5. Entry Points

### 5a. CLI Tool (Primary — Live on PyPI, Built, Open Source)
```bash
pip install churn-cli

churn interview ./my-project
churn interview https://github.com/owner/repo

churn docs ./my-project
churn docs https://github.com/owner/repo --only readme,prd
```
- Runs entirely on user's machine, MIT licensed, source available
- API key stored globally per provider on first use — never asked again
- Multiple AI providers supported and switchable (Gemini, Groq, OpenAI)
- Doc generation is cache-aware: unchanged code skips regeneration; existing docs are updated in place rather than rewritten from scratch
- **GitHub URL input works for both `interview` and `docs`** — shallow-clones to a temp dir, scans, then deletes the clone automatically (success or failure). Private repos supported via a token set with `churn auth github`.

**Not yet built:** rich progress bars (current CLI uses plain `click.echo` status lines).

### 5b. npm Wrapper (Planned)
```bash
npx churn interview ./my-project
npx churn docs ./my-project
```
- Wraps the Python CLI inside an npm package
- Requires Python installed on user's machine
- Not present in current codebase

### 5c. REST API (Planned — Monetized, Closed Source, Ship After CLI)
```
POST /api/interview  { "repo_url": "..." }
POST /api/docs       { "repo_url": "..." }
```
- User sends GitHub repo URL — no personal API key required, Churn's own key is used server-side
- Backend clones, scans, generates, deletes
- Returns structured JSON
- Auth via Firebase Google Login
- Payments via Razorpay
- Not present in current codebase (no FastAPI, Firebase, or Razorpay code exists yet)
- This backend is **not** part of the open-source CLI repo

### 5d. VS Code Extension (Planned)
- Sidebar panel — Interview / Docs tabs
- Calls REST API internally (so it inherits the hosted/paid model, not the free CLI model)
- Not present in current codebase

### 5e. Website — churn.dev (Planned)
- Clean single-idea landing — no clutter
- Paste GitHub URL → get docs or interview questions
- Backed by REST API (hosted, paid tiers)
- Not present in current codebase

---

## 6. Subscription Tiers (Planned — Hosted API + Website Only, Not the CLI)

| Tier | Questions | Docs | Price | Limit |
|---|---|---|---|---|
| **Free** | 10 | README only | ₹0 | 1 time per Google account |
| **Starter** | 30 | README + PRD | Monthly | Resets monthly |
| **Pro** | 50 | All docs + PDF | Monthly (higher) | Resets monthly |

> Applies only to the future hosted REST API / website, where Churn's own key pays for
> the AI calls. **The CLI has no usage limits or tiers — it's free and open source,
> unlimited, gated only by your own API key's rate limits.**

---

## 7. Core Workflow

### Interview Flow
```
[if GitHub URL: clone (temp) → ] SCAN → COMPRESS → AI CALL → churn-output.md (or .json) [→ delete clone]
```

### Docs Flow
```
[if GitHub URL: clone (temp) → ] SCAN → COMPRESS → HASH CHECK (skip if unchanged) → AI CALL (per doc) → churn-docs/ [→ delete clone]
```

Both flows detect a GitHub URL automatically (`https://github.com/owner/repo`) — no separate flag needed. File paths are normalized relative to the project root before hashing/compressing, so re-cloning the same repo on a later run produces the same hash and correctly hits the cache.

---

## 8. Output Formats

### Interview Output
```json
{
  "mid": [{"question": "...", "answer": "..."}]
}
```

### Docs Output
```
churn-docs/
├── README.md       — what it does, setup, usage, tech stack
├── PRD.md          — problem, features, roadmap inferred from code
├── ARCHITECTURE.md — folder structure, data flow, key files
└── REPORT.pdf      — all three combined, shareable (with --only ...,pdf)
```

### Level Definitions (Interview)

| Level | Target | Question Style |
|---|---|---|
| **Fresher** | 0-1 yr | What does this do? Why this tech? Basic architecture |
| **Mid** | 1-3 yr | Design decisions, tradeoffs, error handling |
| **Senior** | 3-5 yr | Security, performance, system design, what you'd change |

---

## 9. Tech Stack

### Built
| Layer | Technology | Reason |
|---|---|---|
| CLI | Python 3.8+ + Click | Live on PyPI |
| File Reading | Python `os` + `pathlib` | Local, no upload needed |
| Git Analysis | `subprocess` → `git log` | Finds frequently-edited files to prioritize |
| Git Clone | `subprocess` → `git clone --depth 1` | Powers GitHub URL support for `interview` and `docs`; temp dir auto-deleted after use |
| AI Providers | Gemini (`google-genai`), Groq, OpenAI | User-switchable via `churn config provider`; Gemini auto-falls back `gemini-flash-latest` → `gemini-2.5-flash` on 503 |
| Interactive Prompts | `questionary` | Level selection, provider/GitHub token entry |
| Config Storage | `~/.churn/config.json` | Per-provider API keys, GitHub token, active provider, misc settings |
| Doc Caching | SHA-256 hash of compressed code (paths normalized relative to project root) | Skips regenerating unchanged docs; updates existing docs in place; stays stable across re-clones of the same repo |
| Output (CLI) | Markdown / JSON / PDF | Configurable |
| PDF Export | `markdown` + `xhtml2pdf` | Pure-Python, no native GTK/Cairo dependency — works out of the box on Windows |

### Planned (not yet built)
| Layer | Technology | Reason |
|---|---|---|
| Progress UI | `rich` | Replace current plain-text status lines |
| REST API | FastAPI | Python-native, fast; closed-source, powers the paid hosted layer |
| Auth (API/website) | Firebase Google Login | Simple, no password needed |
| Payments | Razorpay | India-first, UPI support |
| npm Wrapper | Node.js shell wrapper | Calls Python binary internally |

---

## 10. CLI Flags

### `churn interview`
```bash
churn interview PROJECT_PATH_OR_URL [OPTIONS]

Options:
  -q, --questions INTEGER           Number of questions  [default: 10]
  -l, --level [fresher|mid|senior]  Skip prompt, set level directly
  -o, --output TEXT                 Output file  [default: churn-output.md]
  -f, --format [md|json]            Output format  [default: md]
  -i, --ignore TEXT                 Extra folders to ignore (repeatable)
```

### `churn docs`
```bash
churn docs PROJECT_PATH_OR_URL [OPTIONS]

Options:
  --only TEXT        Comma separated: readme, prd, arch, pdf  [default: readme,prd,arch]
  -o, --output TEXT  Output folder  [default: churn-docs/]
  -i, --ignore TEXT  Extra folders to ignore (repeatable)
  --force            Regenerate every doc even if the code hasn't changed since the last run
```

### `churn auth`
```bash
churn auth login [--provider gemini|groq|openai]
churn auth logout [--provider gemini|groq|openai]
churn auth status
churn auth github [--token TOKEN]
churn auth github --logout
```

### `churn config`
```bash
churn config show
churn config set KEY VALUE
churn config provider [gemini|groq|openai]
churn config open
```

### Global
```bash
churn --version
churn --update
churn --help
```

---

## 11. Files Ignored (Hardcoded)

```
node_modules/   .git/        dist/       build/
__pycache__/    .next/       venv/       churn-env/
.env
```

User can pass additional ignores via `--ignore`.

---

## 12. Privacy & Security

- **No code storage** — processed in memory, not persisted by Churn
- **CLI** — runs entirely on user's machine, no server involved, open source (auditable)
- **GitHub clones** — shallow-cloned into a temp directory and deleted immediately after scanning, whether the run succeeds or fails
- **API key / GitHub token** — stored locally at `~/.churn/config.json`, file permissions restricted to owner where the OS supports it; never transmitted anywhere except directly to the chosen AI provider or GitHub respectively. Both are masked in `churn auth status` and `churn config show`
- **.env files never scanned** — hardcoded in the ignore list
- **Provider API calls** — code is sent to whichever provider is active (Gemini/Groq/OpenAI) for processing only

---

## 13. Deliverables & Milestones

### Phase 1 — CLI MVP ✅
- [x] Recursive project scanner
- [x] Git-based important file detection
- [x] Code compressor
- [x] Gemini API integration
- [x] Markdown output
- [x] Click CLI

### Phase 2 — CLI Polish ✅
- [x] PyPI publish — `pip install churn-cli`
- [x] `--questions`, `--level`, `--output`, `--format`, `--ignore` flags
- [x] `--version` flag
- [x] API key persistent storage
- [x] 503 fallback — auto switches model on high demand
- [x] `pyproject.toml` migration

### Phase 3 — CLI Power Features ✅
- [x] `click.group()` — `churn interview` + `churn docs` subcommands
- [x] `churn docs` — README, PRD, ARCHITECTURE generation
- [x] PDF export — `REPORT.pdf` (via `xhtml2pdf`)
- [x] Multi-provider support — Groq and OpenAI, switchable via `churn config provider`
- [x] `churn auth` — per-provider login/logout/status
- [x] `churn config` — show/set/provider/open
- [x] `churn update` / `--update` — self-update from PyPI
- [x] Doc caching — hash-based skip + in-place doc updates
- [x] GitHub URL support — auto clone → scan → generate → delete, for both public and private (via `churn auth github`) repos
- [x] `churn doctor` — instant, no-AI project health score
- [x] Open sourced under MIT
- [ ] Rich progress bar for all steps (currently plain `click.echo` status lines)

### Phase 4 — npm Wrapper (v0.5.0)
- [ ] Node.js wrapper calling Python CLI internally
- [ ] Published to npm — `npx churn` works globally

### Phase 5 — REST API (v1.0.0, Closed Source, Paid)
- [ ] FastAPI backend
- [ ] Firebase Google Login
- [ ] Razorpay subscription
- [ ] Free / Starter / Pro tiers
- [ ] Rate limiting
- [ ] Deploy — Railway or Render

### Phase 6 — VS Code Extension
- [ ] Sidebar webview — Interview / Docs tabs
- [ ] Calls REST API internally
- [ ] Published to VS Code Marketplace

### Phase 7 — Website
- [ ] Clean single-idea landing (Sarvam-style)
- [ ] Paste GitHub URL → get output
- [ ] No clutter, no feature list — just the idea

---

## 14. Success Metrics

| Metric | Target |
|---|---|
| PyPI installs | 100 in first month |
| GitHub stars | 50 in first month |
| API signups (hosted, once launched) | 50 in first month |
| Paid conversions (hosted, once launched) | 10 in first month |

---

## 15. Out of Scope (V1)

- GitLab / Bitbucket repo URL support — V2
- Custom question focus (`--focus security`) — V2
- All levels at once (`--level all`) — V2
- Mobile app — irrelevant

---

*Built by dhawalshankar · Est. 2026 · CLI open sourced under MIT*