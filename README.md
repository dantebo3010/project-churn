# Churn
> Read your codebase. Generate interview questions.

---

## Install

```bash
pip install churn-cli
```

Requires Python 3.8+ and a Gemini API key from [aistudio.google.com](https://aistudio.google.com)

---

## Usage

```bash
churn /path/to/your/project
```

First run pe Gemini API key maangega — ek baar enter karo, save ho jaata hai globally.

### Options

```bash
churn /path/to/project --level senior          # skip interactive prompt
churn /path/to/project --questions 15          # custom question count (default: 10)
churn /path/to/project --output report.md      # custom output file
churn /path/to/project --format json           # json output instead of markdown
churn /path/to/project --ignore tests/ --ignore migrations/  # skip folders

churn --version   # show version
churn --help      # show all options
```

---

## What It Does

Churn scans a local project directory, identifies the most frequently edited files using `git log`, compresses the code, and sends it to the Gemini API. It returns interview questions with detailed answers, saved as a markdown or JSON file.

---

## Output Example

```markdown
# Churn — MID Level

**Q1: In `matchingService.js`, what are the three criteria for a perfect match?**

The `findMatches` function checks: same campus, userProfile's wantedElectives includes
student's currentElective, and student's wantedElectives includes userProfile's currentElective.

---
```

---

## Files Scanned

**Included:** `.py` `.js` `.ts` `.tsx` `.jsx` `.java` `.go` `.cpp` `.env.example`

**Ignored:** `node_modules/` `.git/` `dist/` `build/` `__pycache__/` `.next/` `venv/` `churn-env/`

---

## Privacy

- No code is stored at any point
- Everything runs locally — no backend server
- Code is sent to Gemini API for processing only
- Gemini API does not use API request data for model training

---

## Tech Stack

- Python 3.8+
- `google-genai` — Gemini API SDK
- `click` — CLI
- `python-dotenv` — environment variables
- `questionary` — interactive prompts

---

## Local Development

```bash
git clone https://github.com/DhawalShankar/project-churn
cd project-churn
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -e .
churn /path/to/project
```

---

## Roadmap

- [x] PyPI publish — `pip install churn-cli`
- [x] Custom question count — `--questions`
- [x] Custom output path — `--output`
- [x] JSON export — `--format json`
- [x] Skip folders — `--ignore`
- [ ] GitHub public repo URL support
- [ ] Groq integration — faster, free alternative
- [ ] VS Code Extension
- [ ] Custom focus flag — `--focus security`
- [ ] PDF export

---

## License

Personal project. All rights reserved.
© 2026 dhawalshankar