# PRD: Churn
> One command. Every doc your project needs. Every question your interview demands.

**Version:** 2.0  
**Status:** In Development  
**Stack (built):** Python · Gemini / Groq / OpenAI  
**Stack (planned, not yet built):** FastAPI · Firebase · Razorpay

---

## 1. Problem Statement

Two problems, one tool:

**For interviews:** Developers struggle to articulate their own projects in interviews. Generic prep exists everywhere — but nothing reads *your* code and prepares *you* for questions about *your* project.

**For documentation:** Developers ship code but skip docs. PRDs, READMEs, architecture docs — all written manually, always outdated, always painful.

Churn solves both. Point it at a codebase. Get everything out.

---

## 2. Product Vision

A developer runs one command against a local project and gets either structured interview Q&A or complete project documentation, generated from their actual code.

**Tagline:** *"Your codebase. Your docs. Your interview. One command."*

---

## 3. Core Commands (Built)

### `churn interview` — Interview Prep
```bash
churn interview ./my-project
churn interview ./my-project --level senior --questions 15
```
Generates level-wise interview Q&A from your codebase.

### `churn docs` — Documentation Generator
```bash
churn docs ./my-project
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

### `churn auth` — Provider Credential Management
```bash
churn auth login [--provider gemini|groq|openai]
churn auth logout [--provider gemini|groq|openai]
churn auth status
```
Set, remove, or inspect stored API keys per provider.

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

> Note: GitHub URL support (`churn interview https://github.com/...`) described in
> earlier drafts of this PRD is **not yet implemented** in the current code — the
> scanner only reads local paths. It remains on the roadmap (Phase 3).

---

## 4. Entry Points

### 4a. CLI Tool (Primary — Live on PyPI, Built)
```bash
pip install churn-cli

churn interview ./my-project
churn interview ./my-project --level mid

churn docs ./my-project
churn docs ./my-project --only readme,prd
```
- Runs entirely on user's machine
- API key stored globally per provider on first use — never asked again
- Multiple AI providers supported and switchable (Gemini, Groq, OpenAI)
- Doc generation is cache-aware: unchanged code skips regeneration; existing docs are updated in place rather than rewritten from scratch

**Not yet built:** GitHub URL auto-clone, rich progress bars (current CLI uses plain `click.echo` status lines).

### 4b. npm Wrapper (Planned)
```bash
npx churn interview ./my-project
npx churn docs ./my-project
```
- Wraps the Python CLI inside an npm package
- Requires Python installed on user's machine
- Not present in current codebase

### 4c. REST API (Planned — Monetized, Ship After CLI)
```
POST /api/interview  { "repo_url": "..." }
POST /api/docs       { "repo_url": "..." }
```
- User sends GitHub repo URL
- Backend clones, scans, generates, deletes
- Returns structured JSON
- Auth via Firebase Google Login
- Payments via Razorpay
- Not present in current codebase (no FastAPI, Firebase, or Razorpay code exists yet)

### 4d. VS Code Extension (Planned)
- Sidebar panel — Interview / Docs tabs
- Calls REST API internally
- Not present in current codebase

### 4e. Website — churn.dev (Planned)
- Clean single-idea landing — no clutter
- Paste GitHub URL → get docs or interview questions
- Backed by REST API
- Not present in current codebase

---

## 5. Subscription Tiers (Planned — API + Website Only)

| Tier | Questions | Docs | Price | Limit |
|---|---|---|---|---|
| **Free** | 10 | README only | ₹0 | 1 time per Google account |
| **Starter** | 30 | README + PRD | Monthly | Resets monthly |
| **Pro** | 50 | All docs + PDF | Monthly (higher) | Resets monthly |

> Applies only to the future REST API / website. The CLI has no usage limits or tiers —
> it's free and unlimited, gated only by your own API key's rate limits.

---

## 6. Core Workflow

### Interview Flow
```
SCAN → COMPRESS → AI CALL → churn-output.md (or .json)
```

### Docs Flow
```
SCAN → COMPRESS → HASH CHECK (skip if unchanged) → AI CALL (per doc) → churn-docs/
```

### GitHub URL Flow (Planned, not built)
```
URL → git clone (temp) → SCAN → COMPRESS → GENERATE → delete clone → output
```

---

## 7. Output Formats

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

## 8. Tech Stack

### Built
| Layer | Technology | Reason |
|---|---|---|
| CLI | Python 3.8+ + Click | Live on PyPI |
| File Reading | Python `os` + `pathlib` | Local, no upload needed |
| Git Analysis | `subprocess` → `git log` | Finds frequently-edited files to prioritize |
| AI Providers | Gemini (`google-genai`), Groq, OpenAI | User-switchable via `churn config provider`; Gemini auto-falls back `gemini-flash-latest` → `gemini-2.5-flash` on 503 |
| Interactive Prompts | `questionary` | Level selection, provider key entry |
| Config Storage | `~/.churn/config.json` | Per-provider API keys, active provider, misc settings |
| Doc Caching | SHA-256 hash of compressed code | Skips regenerating unchanged docs; updates existing docs in place |
| Output (CLI) | Markdown / JSON / PDF | Configurable |
| PDF Export | `markdown` + `xhtml2pdf` | Pure-Python, no native GTK/Cairo dependency — works out of the box on Windows |

### Planned (not yet built)
| Layer | Technology | Reason |
|---|---|---|
| Git Clone | `subprocess` → `git clone` | GitHub URL support |
| Progress UI | `rich` | Replace current plain-text status lines |
| REST API | FastAPI | Python-native, fast |
| Auth (API/website) | Firebase Google Login | Simple, no password needed |
| Payments | Razorpay | India-first, UPI support |
| npm Wrapper | Node.js shell wrapper | Calls Python binary internally |

---

## 9. CLI Flags

### `churn interview`
```bash
churn interview PROJECT_PATH [OPTIONS]

Options:
  -q, --questions INTEGER           Number of questions  [default: 10]
  -l, --level [fresher|mid|senior]  Skip prompt, set level directly
  -o, --output TEXT                 Output file  [default: churn-output.md]
  -f, --format [md|json]            Output format  [default: md]
  -i, --ignore TEXT                 Extra folders to ignore (repeatable)
```

### `churn docs`
```bash
churn docs PROJECT_PATH [OPTIONS]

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

## 10. Files Ignored (Hardcoded)

```
node_modules/   .git/        dist/       build/
__pycache__/    .next/       venv/       churn-env/
.env
```

User can pass additional ignores via `--ignore`.

> Note: earlier drafts of this PRD listed `*.lock`, `*.log`, and `coverage/` as
> hardcoded ignores — these are not present in the current scanner and are not
> currently filtered.

---

## 11. Privacy & Security

- **No code storage** — processed in memory, not persisted by Churn
- **CLI** — runs entirely on user's machine, no server involved
- **API key** — stored locally at `~/.churn/config.json`, file permissions restricted to owner where the OS supports it; never transmitted anywhere except directly to the chosen provider's API
- **.env files never scanned** — hardcoded in the ignore list
- **Provider API calls** — code is sent to whichever provider is active (Gemini/Groq/OpenAI) for processing only

> GitHub-clone-then-delete privacy claims apply only to the planned GitHub URL
> feature, which is not yet implemented.

---

## 12. Deliverables & Milestones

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

### Phase 3 — CLI Power Features ✅ (mostly done)
- [x] `click.group()` — `churn interview` + `churn docs` subcommands
- [x] `churn docs` — README, PRD, ARCHITECTURE generation
- [x] PDF export — `REPORT.pdf` (via `xhtml2pdf`)
- [x] Multi-provider support — Groq and OpenAI, switchable via `churn config provider`
- [x] `churn auth` — per-provider login/logout/status
- [x] `churn config` — show/set/provider/open
- [x] `churn update` / `--update` — self-update from PyPI
- [x] Doc caching — hash-based skip + in-place doc updates
- [ ] GitHub URL support — auto clone → scan → generate → delete
- [ ] Rich progress bar for all steps (currently plain `click.echo` status lines)

### Phase 4 — npm Wrapper (v0.4.0)
- [ ] Node.js wrapper calling Python CLI internally
- [ ] Published to npm — `npx churn` works globally

### Phase 5 — REST API (v1.0.0)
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

## 13. Success Metrics

| Metric | Target |
|---|---|
| PyPI installs | 100 in first month |
| API signups | 50 in first month |
| GitHub stars | 50 in first month |
| Paid conversions | 10 in first month |

---

## 14. Out of Scope (V1)

- Private GitHub repo support — V2
- Custom question focus (`--focus security`) — V2
- All levels at once (`--level all`) — V2
- Mobile app — irrelevant

---

*Built by dhawalshankar · Est. 2026 · All rights reserved*