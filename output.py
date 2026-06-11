def save(data: dict, path: str = "churn-output.md"):
    with open(path, 'w') as f:
        for level, questions in data.items():
            f.write(f"\n## {level.upper()}\n\n")
            for i, qa in enumerate(questions, 1):
                f.write(f"**Q{i}: {qa['question']}**\n\n")
                f.write(f"{qa['answer']}\n\n---\n\n")
    print(f"✅ Saved to {path}")