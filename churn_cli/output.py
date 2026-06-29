# output.py
import os
import json

def save(data: dict, level: str, path: str = "churn-output.md", fmt: str = "md"):
    if fmt == "json":
        # auto switch extension if user didn't specify
        if path.endswith(".md"):
            path = path.replace(".md", ".json")
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    else:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f"# Churn — {level.upper()} Level\n\n")
            for i, qa in enumerate(data.get(level, []), 1):
                f.write(f"**Q{i}: {qa['question']}**\n\n")
                f.write(f"{qa['answer']}\n\n---\n\n")

    print(f"✅ Saved to {path}")