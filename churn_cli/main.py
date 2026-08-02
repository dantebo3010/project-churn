import click
import questionary
from importlib.metadata import version as pkg_version
from .scanner import scan
from .compressor import compress
from .gemini import generate, generate_docs
from .output import save, save_docs

LEVEL_CHOICES = {
    "Fresher  (0-1 yr)": "fresher",
    "Mid      (1-3 yr)": "mid",
    "Senior   (3-5 yr)": "senior",
}

VALID_DOC_TYPES = {"readme", "prd", "arch", "pdf"}
DOC_ORDER = ["readme", "prd", "arch"]  # generation + file order


@click.group()
@click.version_option(version=pkg_version("churn-cli"), prog_name="churn")
def cli():
    """Churn — read your codebase. Get interview prep or full documentation."""
    pass


@cli.command()
@click.argument('project_path')
@click.option('--questions', '-q', default=10, show_default=True, help='Number of questions to generate')
@click.option('--level', '-l', type=click.Choice(['fresher', 'mid', 'senior']), default=None, help='Skip prompt, set level directly')
@click.option('--output', '-o', default='churn-output.md', show_default=True, help='Output file path')
@click.option('--format', '-f', 'fmt', type=click.Choice(['md', 'json']), default='md', show_default=True, help='Output format')
@click.option('--ignore', '-i', multiple=True, help='Extra folders to ignore (can use multiple times)')
def interview(project_path, questions, level, output, fmt, ignore):
    """Generate level-wise interview Q&A from a codebase."""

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


@cli.command()
@click.argument('project_path')
@click.option('--only', default='readme,prd,arch', show_default=True,
              help='Comma separated: readme, prd, arch, pdf')
@click.option('--output', '-o', default='churn-docs', show_default=True, help='Output folder')
@click.option('--ignore', '-i', multiple=True, help='Extra folders to ignore (can use multiple times)')
def docs(project_path, only, output, ignore):
    """Generate README, PRD, ARCHITECTURE (and optional REPORT.pdf) from a codebase."""

    requested = {x.strip().lower() for x in only.split(',') if x.strip()}
    unknown = requested - VALID_DOC_TYPES
    if unknown:
        click.echo(f"⚠️  Unknown doc type(s): {', '.join(sorted(unknown))}. Valid: readme, prd, arch, pdf")

    doc_types = [d for d in DOC_ORDER if d in requested]
    if not doc_types:
        # nothing valid (or only "pdf" passed) — fall back to all three
        doc_types = DOC_ORDER[:]
    want_pdf = 'pdf' in requested

    click.echo("🔍 Scanning...")
    files = scan(project_path, extra_ignore=set(ignore))
    click.echo(f"📁 Found {len(files)} files")
    click.echo("⚡ Compressing...")
    code = compress(files)

    generated = {}
    for doc_type in doc_types:
        click.echo(f"🤖 Generating {doc_type.upper()}...")
        generated[doc_type] = generate_docs(code, doc_type, project_path)

    save_docs(generated, output_dir=output, make_pdf=want_pdf)


if __name__ == '__main__':
    cli()