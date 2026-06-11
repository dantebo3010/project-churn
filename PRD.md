# PRD: Churn
> Interview prep tool that reads your codebase and generates level-wise Q&A

**Version:** 1.1  
**Status:** In Development  
**Stack:** Python · Gemini API · FastAPI · Firebase · Razorpay

---

## 1. Problem Statement

Developers struggle to articulate their own projects in interviews. Generic interview prep exists everywhere — but nothing reads *your* code and prepares *you* for questions about *your* project. Churn fills this gap.

---

## 2. Product Vision

A developer runs a CLI command or hits an API endpoint, points it at their project or GitHub repo, and gets structured interview questions with answers — at 3 experience levels.

**Tagline:** *"Your project. Your interview. Your questions."*

---

## 3. Entry Points

### 3a. CLI Tool (Primary — Ship First)
```bash
pip install churn

# Local project
churn ./my-project

# Public GitHub repo (auto clone → scan → delete)
churn https://github.com/username/repo
```
- Output saved as `churn-output.md`
- Runs entirely on user's machine
- User brings their own Gemini API key

### 3b. npm Wrapper (Secondary)
```bash
npx churn ./my-project
```
- Wraps the Python CLI inside an npm package
- Requires Python installed on user's machine
- For JS/Node developers who prefer npx

### 3c. REST API (Monetized — Ship After CLI)
```
POST /api/churn
{ "repo_url": "https://github.com/username/repo" }
```
- User sends GitHub repo URL
- Backend clones, scans, generates, deletes
- Returns structured JSON questions
- Auth via Firebase Google Login
- Payments via Razorpay

---

## 4. Subscription Tiers (API Only)

| Tier | Questions | Price | Limit |
|---|---|---|---|
| **Free** | 10 | ₹0 | 1 time per Google account |
| **Starter** | 30 | Monthly subscription | Resets monthly |
| **Pro** | 50 | Monthly subscription (higher) | Resets monthly |

- Rate limiting: Google account based (1 free attempt per account)
- After free tier — must subscribe to continue

---

## 5. Core Workflow

```
Step 1: SCAN       → Recursive scan of all subfolders, ignore junk
Step 2: FILTER     → Top edited files via git log --stat
Step 3: COMPRESS   → Strip comments + blank lines → condensed text
Step 4: AI CALL    → Send to Gemini Flash API → structured JSON
Step 5: OUTPUT     → Save as churn-output.md (CLI) or return JSON (API)
```

### Git URL Flow (CLI + API)
```
URL received → git clone → scan → compress → generate → delete clone
```

---

## 6. Output Format

15 questions total — 5 per level:

```json
{
  "fresher": [{"question": "...", "answer": "..."}],
  "mid":     [{"question": "...", "answer": "..."}],
  "senior":  [{"question": "...", "answer": "..."}]
}
```

### Level Definitions

| Level | Target | Question Style |
|---|---|---|
| **Fresher** | 0-1 yr | What does this do? Why this tech? Basic architecture |
| **Mid** | 1-3 yr | Design decisions, tradeoffs, error handling |
| **Senior** | 3-5 yr | Security, performance, system design, what you'd change |

---

## 7. Tech Stack

| Layer | Technology | Reason |
|---|---|---|
| CLI | Python 3.12 + Click | Already built, works today |
| File Reading | Python `os` + `pathlib` | Local, no upload needed |
| Git Analysis | `subprocess` → `git log` | Finds important files |
| AI Engine | Gemini Flash (`google-genai`) | Free tier generous, fast |
| Output (CLI) | Markdown file | Simple, no dependencies |
| REST API | FastAPI | Python-native, fast |
| Auth | Firebase Google Login | Simple, no password needed |
| Payments | Razorpay | India-first, UPI support |
| npm Wrapper | Node.js shell wrapper | Calls Python binary internally |

---

## 8. Files Ignored (Hardcoded)

```
node_modules/   .git/        dist/       build/
__pycache__/    .next/       venv/       churn-env/
.env            *.lock       *.log       coverage/
```

---

## 9. Gemini Prompt

```
You are a senior software engineer conducting a technical interview.
Analyze this codebase and generate 5 interview questions with answers for 3 levels.
Return ONLY valid JSON. No explanation. No markdown.

Format:
{
  "fresher": [{"question": "...", "answer": "..."}],
  "mid":     [{"question": "...", "answer": "..."}],
  "senior":  [{"question": "...", "answer": "..."}]
}

Codebase:
[COMPRESSED CODE]
```

---

## 10. Privacy & Security

- **No code storage** — processed in memory, wiped immediately
- **CLI** — runs entirely on user's machine, no server involved
- **API** — cloned repo deleted after processing
- **Gemini paid tier** — user code not used for model training
- **.env files never scanned** — hardcoded in ignore list

---

## 11. Deliverables & Milestones

### Phase 1 — CLI MVP ✅ (Done)
- [x] Recursive project scanner
- [x] Git-based important file detection
- [x] Code compressor
- [x] Gemini API integration
- [x] Markdown output — `churn-output.md`
- [x] Click CLI — `python main.py ./path`

### Phase 2 — CLI Polish
- [ ] GitHub public repo URL support — auto clone → scan → delete
- [ ] Progress indicators — Scanning... Compressing... Generating...
- [ ] Graceful error handling — no git? no API key? clear messages
- [ ] PyPI publish — `pip install churn`

### Phase 3 — npm Wrapper
- [ ] Node.js wrapper that calls Python CLI internally
- [ ] Published to npm — `npx churn` works globally

### Phase 4 — REST API
- [ ] FastAPI backend
- [ ] Firebase Google Login integration
- [ ] Razorpay subscription integration
- [ ] Free tier — 10 questions, 1 time per Google account
- [ ] Starter tier — 30 questions/month
- [ ] Pro tier — 50 questions/month
- [ ] Rate limiting — account based
- [ ] Deploy — Railway or Render

### Phase 5 — VS Code Extension
- [ ] Sidebar webview panel
- [ ] 3 tabs — Fresher / Mid / Senior
- [ ] Calls REST API internally
- [ ] Published to VS Code Marketplace

---

## 12. Success Metrics

| Metric | Target |
|---|---|
| PyPI installs | 100 in first month |
| API signups | 50 in first month |
| GitHub stars | 50 in first month |
| Paid conversions | 10 in first month |

---

## 13. Out of Scope (V1)

- Private GitHub repo support — V2
- PDF export — V2
- Custom question focus (`--focus security`) — V2
- Mobile app — irrelevant

---

*Built by dhawalshankar · Est. 2026 · All rights reserved*