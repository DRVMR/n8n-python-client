"""Setup script for n8n-python-client."""
from setuptools import find_packages, setup

setup(
    name="n8n-python-client",
    version="1.0.0",
    author="DRVMR",
    author_email="arma@moriusk.digital",
    description="Python SDK and CLI for n8n workflow automation",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/DRVMR/n8n-python-client",
    packages=find_packages(exclude=["examples", "tests"]),
    install_requires=[
        "httpx>=0.27.0",
        "pydantic>=2.0.0",
        "click>=8.0.0",
    ],
    entry_points={
        "console_scripts": [
            "n8n-cli=cli.main:cli",
        ],
    },
    python_requires=">=3.11",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    keywords="n8n automation workflow api client sdk cli",
)
