from setuptools import find_packages, setup


setup(
    name="cognodb-cloud-benchmark",
    version="1.0.0",
    description="Reproducible graph database benchmark harness for CognoDB Assignment 1",
    package_dir={"": "src"},
    packages=find_packages("src"),
    python_requires=">=3.9",
    install_requires=[
        "neo4j>=5.20,<6",
        "python-dotenv>=1.0,<2",
        "redis>=5.0,<6",
        "kuzu>=0.8,<1",
        "pyyaml>=6.0,<7",
    ],
    extras_require={"dev": ["pytest>=8,<9"]},
    entry_points={"console_scripts": ["graphbench=graphbench.cli:main"]},
)
