from setuptools import setup, find_packages

setup(
    name="churn-cli",
    version="0.1.2",
    packages=find_packages(),
    install_requires=[
        "google-genai",
        "click",
        "python-dotenv",
        "questionary",
    ],
    entry_points={
        "console_scripts": [
            "churn=churn_cli.main:churn",
        ],
    },
    author="dhawalshankar",
    description="Read your codebase. Generate interview questions.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    python_requires=">=3.8",
)