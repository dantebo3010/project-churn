"""churn doctor — fast, non-AI health checks on a project.

Everything here is pure file-presence / heuristic scoring (no model calls),
so `churn doctor` runs instantly and for free. README/ARCHITECTURE quality
scoring here is heuristic only (length + section coverage) — a smarter
AI-judged version can be layered on top later without changing this file's
public interface (run_doctor / check results stay the same shape).
"""

import os
import re


# ── individual checks ────────────────────────────────────────────────

def _exists_any(project_path: str, *candidates: str) -> str | None:
    """Returns the first candidate (relative path) that exists under project_path, else None."""
    for rel in candidates:
        if os.path.exists(os.path.join(project_path, rel)):
            return rel
    return None


def check_license(project_path: str) -> dict:
    found = _exists_any(project_path, "LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
    return {"name": "License", "present": bool(found), "detail": found}


def check_docker(project_path: str) -> dict:
    found = _exists_any(project_path, "Dockerfile", "docker-compose.yml", "docker-compose.yaml")
    return {"name": "Docker", "present": bool(found), "detail": found}


def check_ci(project_path: str) -> dict:
    """Detects any CI config — GitHub Actions or otherwise. This is the ONLY
    check that feeds into scoring for the CI category; check_github_actions()
    below is purely informational display (so we don't double-penalize the
    same missing thing twice)."""
    workflows_dir = os.path.join(project_path, ".github", "workflows")
    has_gha = os.path.isdir(workflows_dir) and any(
        f.endswith((".yml", ".yaml")) for f in os.listdir(workflows_dir)
    ) if os.path.isdir(workflows_dir) else False

    other = _exists_any(
        project_path,
        ".gitlab-ci.yml", ".circleci/config.yml", "azure-pipelines.yml",
        "Jenkinsfile", ".travis.yml",
    )
    present = has_gha or bool(other)
    detail = ".github/workflows/" if has_gha else other
    return {"name": "CI/CD", "present": present, "detail": detail}


def check_github_actions(project_path: str) -> dict:
    """Informational only (shown in the report) — NOT separately weighted in
    scoring, since it's a subset of check_ci() and would otherwise double-count
    the same missing workflow."""
    workflows_dir = os.path.join(project_path, ".github", "workflows")
    present = os.path.isdir(workflows_dir) and any(
        f.endswith((".yml", ".yaml")) for f in os.listdir(workflows_dir)
    )
    return {"name": "GitHub Actions", "present": present, "detail": ".github/workflows/" if present else None}


def check_gitignore(project_path: str) -> dict:
    found = _exists_any(project_path, ".gitignore")
    return {"name": ".gitignore", "present": bool(found), "detail": found}


def check_tests(project_path: str) -> dict:
    found = _exists_any(project_path, "tests", "test", "__tests__", "spec")
    return {"name": "Tests", "present": bool(found), "detail": found}


def check_env_example(project_path: str) -> dict:
    found = _exists_any(project_path, ".env.example", ".env.sample")
    return {"name": ".env.example", "present": bool(found), "detail": found}


# ── heuristic scoring (README / ARCHITECTURE) — no AI call ────────────

README_SECTIONS = ["install", "usage", "setup", "example", "getting started"]


def _score_markdown_doc(path: str, expected_sections: list[str]) -> int | None:
    """0-10 heuristic score: presence + length + how many expected keywords/sections
    show up. Not a substitute for an AI read, but free and instant."""
    if not os.path.exists(path):
        return None

    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except Exception:
        return None

    if not text.strip():
        return 0

    score = 0
    word_count = len(text.split())

    # length signal — capped contribution
    if word_count >= 300:
        score += 4
    elif word_count >= 100:
        score += 2
    elif word_count >= 30:
        score += 1

    # heading structure signal
    headings = re.findall(r"^#{1,3}\s+.+", text, flags=re.MULTILINE)
    if len(headings) >= 4:
        score += 3
    elif len(headings) >= 2:
        score += 2
    elif len(headings) >= 1:
        score += 1

    # expected-keyword coverage
    lower = text.lower()
    hits = sum(1 for kw in expected_sections if kw in lower)
    score += min(hits, 3)

    return min(score, 10)


def score_readme(project_path: str) -> int | None:
    path = _exists_any(project_path, "README.md", "readme.md", "Readme.md")
    if not path:
        return None
    return _score_markdown_doc(os.path.join(project_path, path), README_SECTIONS)


def score_architecture(project_path: str) -> int | None:
    path = _exists_any(project_path, "ARCHITECTURE.md", "docs/ARCHITECTURE.md")
    if not path:
        return None
    return _score_markdown_doc(
        os.path.join(project_path, path),
        ["folder", "structure", "flow", "module", "design"],
    )


# ── aggregation ─────────────────────────────────────────────────────

# weights sum to 100. GitHub Actions is intentionally excluded here — it's
# a subset of "ci" (see check_github_actions docstring) and would otherwise
# double-penalize the same missing CI setup twice.
WEIGHTS = {
    "readme": 30,
    "architecture": 15,
    "license": 10,
    "docker": 5,       # optional for most CLI/script projects — low weight
    "ci": 15,
    "gitignore": 5,
    "tests": 20,
}


def _grade_from_percent(pct: float) -> str:
    if pct >= 95: return "A+"
    if pct >= 90: return "A"
    if pct >= 85: return "A-"
    if pct >= 80: return "B+"
    if pct >= 75: return "B"
    if pct >= 70: return "B-"
    if pct >= 65: return "C+"
    if pct >= 60: return "C"
    if pct >= 50: return "C-"
    if pct >= 35: return "D"
    return "F"


def run_doctor(project_path: str) -> dict:
    """Runs every check and returns a structured report:
    {
      "readme": {"score": 9, "max": 10},
      "architecture": {"score": None, "max": 10},   # None = file missing
      "checks": [ {"name": ..., "present": bool, "detail": ...}, ... ],
      "overall_pct": 87.0,
      "grade": "B+",
      "recommendations": [ "..." ],
    }
    """
    readme_score = score_readme(project_path)
    arch_score = score_architecture(project_path)

    checks = [
        check_license(project_path),
        check_docker(project_path),
        check_ci(project_path),
        check_github_actions(project_path),
        check_gitignore(project_path),
        check_tests(project_path),
        check_env_example(project_path),
    ]

    # weighted overall score, out of 100
    earned = 0.0
    possible = 0.0

    possible += WEIGHTS["readme"]
    earned += WEIGHTS["readme"] * ((readme_score or 0) / 10)

    possible += WEIGHTS["architecture"]
    earned += WEIGHTS["architecture"] * ((arch_score or 0) / 10)

    check_weight_key_map = {
        "License": "license",
        "Docker": "docker",
        "CI/CD": "ci",
        # "GitHub Actions" intentionally not in this map — it's a subset of
        # "CI/CD" (see check_github_actions docstring), shown for information
        # only and not scored separately to avoid double-penalizing.
        ".gitignore": "gitignore",
        "Tests": "tests",
    }
    for c in checks:
        key = check_weight_key_map.get(c["name"])
        if key is None:
            continue  # .env.example is informational only, not scored
        possible += WEIGHTS[key]
        earned += WEIGHTS[key] if c["present"] else 0

    overall_pct = (earned / possible * 100) if possible else 0.0
    grade = _grade_from_percent(overall_pct)

    recommendations = []
    if readme_score is None:
        recommendations.append("No README.md found — add one, it's the first thing an interviewer opens.")
    elif readme_score < 6:
        recommendations.append("README is thin — add setup/usage sections with real examples.")
    if not any(c["name"] == "License" and c["present"] for c in checks):
        recommendations.append("Add a LICENSE file — takes 30 seconds and shows the project is usable.")
    if not any(c["name"] == "CI/CD" and c["present"] for c in checks):
        recommendations.append("No CI/CD detected — even a basic test-on-push workflow helps.")
    if not any(c["name"] == "Tests" and c["present"] for c in checks):
        recommendations.append("No tests folder found — interviewers often ask about testing strategy.")
    if arch_score is None:
        recommendations.append("No ARCHITECTURE.md — run `churn docs --only arch` to generate one.")

    return {
        "readme": {"score": readme_score, "max": 10},
        "architecture": {"score": arch_score, "max": 10},
        "checks": checks,
        "overall_pct": round(overall_pct, 1),
        "grade": grade,
        "recommendations": recommendations,
    }


# ── CLI rendering ───────────────────────────────────────────────────

def _bar(score: int, max_score: int = 10, width: int = 10) -> str:
    filled = round((score / max_score) * width)
    return "●" * filled + "○" * (width - filled)


def render_report(report: dict) -> str:
    lines = []
    lines.append("")

    r = report["readme"]
    if r["score"] is not None:
        lines.append(f"  README         {_bar(r['score'])}  {r['score']}/10")
    else:
        lines.append(f"  README         {'○' * 10}  missing")

    a = report["architecture"]
    if a["score"] is not None:
        lines.append(f"  Architecture   {_bar(a['score'])}  {a['score']}/10")
    else:
        lines.append(f"  Architecture   {'○' * 10}  missing")

    for c in report["checks"]:
        mark = "✓ Present" if c["present"] else "✗ Missing"
        lines.append(f"  {c['name']:<14} {mark}")

    lines.append("")
    lines.append(f"  Overall: {report['grade']} ({report['overall_pct']}%)")

    if report["recommendations"]:
        lines.append("")
        for rec in report["recommendations"]:
            lines.append(f"  → {rec}")

    lines.append("")
    return "\n".join(lines)