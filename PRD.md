```markdown
# PRD: Churn
> One command. Every doc your project needs. Every question your interview demands.

**Version:** 1.3  
**Status:** In Development  
**Stack:** Python · Gemini API · FastAPI · Firebase · Razorpay

---

## 1. Problem Statement

Two problems, one tool:

**For interviews:** Developers struggle to articulate their own projects in interviews. Generic prep exists everywhere — but nothing reads *your* code and prepares *you* for questions about *your* project.

**For documentation:** Developers ship code but skip docs. PRDs, READMEs, architecture docs — all written manually, always outdated, always painful.

Churn solves both. Point it at a codebase. Get everything out.

---

## 2. Product Vision

A developer runs one command — local path or GitHub URL — and gets either structured interview Q&A or complete project documentation, generated from their actual code.

**Tagline:** *"Your codebase. Your docs. Your interview. One command."*

---

## 3. Two Core Commands

### `churn interview` — Interview Prep
```bash
churn interview ./my-project
churn interview https://github.com/username/repo
churn interview ./my-project --level senior --questions 15
```
Generates level-wise interview Q&A from your codebase.

### `churn docs` — Documentation Generator
```bash
churn docs ./my-project
churn docs https://github.com/username/repo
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

---

## 4. Entry Points

### 4a. CLI Tool (Primary — Live on PyPI)
```bash
pip install churn-cli

# Interview prep
churn interview ./my-project
churn interview https://github.com/username/repo --level mid

# Docs generation
churn docs ./my-project
churn docs https://github.com/username/repo --only readme,prd
```
- Runs entirely on user's machine
- GitHub URL support — auto clone → scan → generate → delete
- API key stored globally on first run — never asked again
- Rich progress bar for all long operations

### 4b. npm Wrapper (Secondary)
```bash
npx churn interview ./my-project
npx churn docs ./my-project
```
- Wraps the Python CLI inside an npm package
- Requires Python installed on user's machine
- For JS/Node developers who prefer npx

### 4c. REST API (Monetized — Ship After CLI)
```
POST /api/interview  { "repo_url": "..." }
POST /api/docs       { "repo_url": "..." }
```
- User sends GitHub repo URL
- Backend clones, scans, generates, deletes
- Returns structured JSON
- Auth via Firebase Google Login
- Payments via Razorpay

### 4d. VS Code Extension
- Sidebar panel — Interview / Docs tabs
- Calls REST API internally
- Works on currently open project

### 4e. Website (churn.dev)
- Clean single-idea landing — no clutter
- Paste GitHub URL → get docs or interview questions
- Backed by REST API

---

## 5. Subscription Tiers (API + Website Only)

| Tier | Questions | Docs | Price | Limit |
|---|---|---|---|---|
| **Free** | 10 | README only | ₹0 | 1 time per Google account |
| **Starter** | 30 | README + PRD | Monthly | Resets monthly |
| **Pro** | 50 | All docs + PDF | Monthly (higher) | Resets monthly |

---

## 6. Core Workflow

### Interview Flow
```
SCAN → FILTER → COMPRESS → AI CALL → churn-output.md
```

### Docs Flow
```
SCAN → FILTER → COMPRESS → AI CALL (per doc) → churn-docs/
```

### GitHub URL Flow
```
URL → git clone (temp) → SCAN → COMPRESS → GENERATE → delete clone → output
```

Progress bar shown for every step.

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
└── REPORT.pdf      — all three combined, shareable
```

### Level Definitions (Interview)

| Level | Target | Question Style |
|---|---|---|
| **Fresher** | 0-1 yr | What does this do? Why this tech? Basic architecture |
| **Mid** | 1-3 yr | Design decisions, tradeoffs, error handling |
| **Senior** | 3-5 yr | Security, performance, system design, what you'd change |

---

## 8. Tech Stack

| Layer | Technology | Reason |
|---|---|---|
| CLI | Python 3.8+ + Click | Live on PyPI |
| File Reading | Python `os` + `pathlib` | Local, no upload needed |
| Git Analysis | `subprocess` → `git log` | Finds important files |
| Git Clone | `subprocess` → `git clone` | GitHub URL support |
| AI Engine | Gemini Flash (`google-genai`) | Free tier generous, fast |
| AI Fallback | Groq (LLaMA 3.3 70B) | Free, faster than Gemini |
| Progress UI | `rich` | Clean terminal progress bars |
| Output (CLI) | Markdown / JSON / PDF | Configurable |
| PDF Export | `weasyprint` / `reportlab` | Markdown to PDF |
| REST API | FastAPI | Python-native, fast |
| Auth | Firebase Google Login | Simple, no password needed |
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
      --version                     Show version and exit
      --help                        Show this message and exit
```

### `churn docs`
```bash
churn docs PROJECT_PATH [OPTIONS]

Options:
  --only TEXT        Comma separated: readme, prd, arch, pdf  [default: all]
  -o, --output TEXT  Output folder  [default: churn-docs/]
  -i, --ignore TEXT  Extra folders to ignore (repeatable)
      --help         Show this message and exit
```

---

## 10. Files Ignored (Hardcoded)

```
node_modules/   .git/        dist/       build/
__pycache__/    .next/       venv/       churn-env/
.env            *.lock       *.log       coverage/
```

User can pass additional ignores via `--ignore`.

---

## 11. Privacy & Security

- **No code storage** — processed in memory, wiped immediately
- **CLI** — runs entirely on user's machine, no server involved
- **GitHub clone** — deleted immediately after processing
- **API** — cloned repo deleted after processing
- **Gemini paid tier** — user code not used for model training
- **.env files never scanned** — hardcoded in ignore list
- **API key** — stored locally at `~/.churn/config.json`, never transmitted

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

### Phase 3 — CLI Power Features (v0.3.0)
- [ ] `click.group()` — `churn interview` + `churn docs` subcommands
- [ ] `churn docs` — README, PRD, ARCHITECTURE generation
- [ ] PDF export — `REPORT.pdf`
- [ ] GitHub URL support — auto clone → scan → generate → delete
- [ ] Rich progress bar for all steps
- [ ] Groq integration — faster, free fallback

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
```