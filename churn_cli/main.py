# main.py
import click
import questionary
from importlib.metadata import version as pkg_version
from .scanner import scan
from .compressor import compress
from .gemini import generate
from .output import save

LEVEL_CHOICES = {
    "Fresher  (0-1 yr)": "fresher",
    "Mid      (1-3 yr)": "mid",
    "Senior   (3-5 yr)": "senior",
}

@click.command()
@click.argument('project_path')
@click.option('--questions', '-q', default=10, show_default=True, help='Number of questions to generate')
@click.option('--level', '-l', type=click.Choice(['fresher', 'mid', 'senior']), default=None, help='Skip prompt, set level directly')
@click.option('--output', '-o', default='churn-output.md', show_default=True, help='Output file path')
@click.option('--format', '-f', 'fmt', type=click.Choice(['md', 'json']), default='md', show_default=True, help='Output format')
@click.option('--ignore', '-i', multiple=True, help='Extra folders to ignore (can use multiple times)')
@click.version_option(version=pkg_version("churn-cli"), prog_name="churn")
def churn(project_path, questions, level, output, fmt, ignore):

    # Level — skip prompt if --level passed
    if not level:
        choice = questionary.select(
            "Select experience level:",
            choices=list(LEVEL_CHOICES.keys())
        ).ask()
        if not choice:
            click.echo("No level selected. Exiting.")
            return
        level = LEVEL_CHOICES[choice]

    click.echo("🔍 Scanning...")
    files = scan(project_path, extra_ignore=set(ignore))
    click.echo(f"📁 Found {len(files)} files")
    click.echo("⚡ Compressing...")
    code = compress(files)
    click.echo("🤖 Generating questions...")
    data = generate(code, level, n=questions)
    save(data, level, path=output, fmt=fmt)

if __name__ == '__main__':
    churn()