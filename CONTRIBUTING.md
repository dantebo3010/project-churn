# Contributing to Churn

Thanks for helping improve Churn. Bug fixes, documentation, tests, provider
improvements, and usability ideas are welcome.

## Before starting

- Search existing issues before reporting or implementing a change.
- Open an issue before starting a large feature or changing public CLI behavior.
- Keep pull requests focused and include tests for behavior changes.
- Do not submit generated output, credentials, private source code, or unrelated
  changes.
- Only contribute content you created or have permission to share.

## Development setup

Churn requires Python 3.10 or later.

```bash
git clone https://github.com/DhawalShankar/project-churn.git
cd project-churn
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS/Linux
source .venv/bin/activate
```

Install the package and its required dependencies:

```bash
python -m pip install -e .
```

Optional features can be installed when needed:

```bash
python -m pip install -e ".[pdf,groq,openai]"
```

Run the CLI locally with `churn --help`.

## Run checks

Run the CI smoke checks locally:

```bash
python -m compileall -q churn_cli
churn --help
```

There is not yet a behavioral test suite. For command changes, also manually
try the affected command with a small, non-sensitive sample project. A test
suite is tracked as an open project issue.

## Pull requests

- Explain the problem and the behavior changed.
- Link the related issue when available.
- List the checks you ran and their results.
- Update the README or PRD when commands, options, provider behavior, or privacy
  expectations change.
- Do not include real API keys, GitHub tokens, `.env` files, or generated
  project output.

By submitting a contribution, you agree that it may be distributed under this
repository's [MIT License](LICENSE). Identify any third-party or differently
licensed material in your contribution.

Please also follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security
concerns privately using [SECURITY.md](SECURITY.md).
