import click
from scanner import scan
from compressor import compress
from gemini import generate
from output import save

@click.command()
@click.argument('project_path')
def churn(project_path):
    print("🔍 Scanning...")
    files = scan(project_path)
    print(f"📁 Found {len(files)} files")
    
    print("⚡ Compressing...")
    code = compress(files)
    
    print("🤖 Generating questions...")
    data = generate(code)
    
    save(data)

if __name__ == '__main__':
    churn()