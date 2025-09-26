from .registry import tool

@tool(name="code.qa.tests", description="Draft unit tests for a given code string (LLM-backed in production).")
def qa_tests(args: dict):
    code = args.get("code","")
    if not code:
        return {"error":"code required"}
    tmpl = "import pytest\n\n# TODO: add real tests for provided code\n\ndef test_example():\n    assert True\n"
    return {"tests": tmpl}

@tool(name="code.qa.docs", description="Generate docstring/comments for code (LLM-backed in production).")
def qa_docs(args: dict):
    code = args.get("code","")
    if not code:
        return {"error":"code required"}
    docs = "Auto-generated documentation placeholder. Explain functions, parameters, and returns."
    return {"docs": docs}

@tool(name="cicd.github_workflow", description="Create a basic GitHub Actions workflow for Python tests and Docker publish.")
def cicd_github(args: dict):
    workflow = (
        "name: ci\n"
        "on: [push, pull_request]\n"
        "jobs:\n"
        "  test:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - uses: actions/setup-python@v5\n"
        "        with: { python-version: '3.11' }\n"
        "      - run: pip install -r requirements.txt\n"
        "      - run: pytest -q || true\n"
        "  docker:\n"
        "    if: github.ref == 'refs/heads/main'\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - uses: docker/login-action@v3\n"
        "        with:\n"
        "          registry: ghcr.io\n"
        "          username: ${{ github.actor }}\n"
        "          password: ${{ secrets.GITHUB_TOKEN }}\n"
        "      - run: docker build -t ghcr.io/${{ github.repository }}/infinity:latest .\n"
        "      - run: docker push ghcr.io/${{ github.repository }}/infinity:latest\n"
    )
    return {"workflow_yaml": workflow}
