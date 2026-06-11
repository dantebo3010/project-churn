import click
import questionary
from .scanner import scan
from .compressor import compress
from .gemini import generate
from .output import save

@click.command()
@click.argument('project_path')
def churn(project_path):
    # Level selection
    level = questionary.select(
        "Select experience level:",
        choices=[
            "Fresher  (0-1 yr)",
            "Mid      (1-3 yr)",
            "Senior   (3-5 yr)"
        ]
    ).ask()

    if not level:
        click.echo("No level selected. Exiting.")
        return

    level_key = level.split()[0].lower()  # fresher / mid / senior

    print("🔍 Scanning...")
    files = scan(project_path)
    print(f"📁 Found {len(files)} files")

    print("⚡ Compressing...")
    code = compress(files)

    print("🤖 Generating questions...")
    data = generate(code, level_key)

    save(data, level_key)

if __name__ == '__main__':
    churn()