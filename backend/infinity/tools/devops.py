from .registry import tool
import os, json, shutil, subprocess, tempfile, textwrap
from github import Github

@tool(name="project.scaffold", description="Create a new project with structure and files.")
def project_scaffold(args: dict):
    name = args.get("name","my_app")
    files = args.get("files", {})
    root = args.get("root","./data/projects")
    os.makedirs(root, exist_ok=True)
    proj = os.path.join(root, name)
    os.makedirs(proj, exist_ok=True)
    for path, content in files.items():
        full = os.path.join(proj, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
    return {"ok": True, "path": proj}

@tool(name="devops.docker_build", description="Build a Docker image from a path.", requires_approval=True)
def docker_build(args: dict):
    path = args.get("path",".")
    tag = args.get("tag","infinity-build:latest")
    cmd = ["bash","-lc", f"docker build -t {tag} {path}"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return {"returncode": p.returncode, "stdout": p.stdout[-4000:], "stderr": p.stderr[-4000:], "tag": tag}

@tool(name="devops.docker_run", description="Run a Docker container.", requires_approval=True)
def docker_run(args: dict):
    image = args.get("image")
    ports = args.get("ports","-p 8000:8000")
    cmd = ["bash","-lc", f"docker run --rm -d {ports} {image}"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return {"returncode": p.returncode, "stdout": p.stdout[-4000:], "stderr": p.stderr[-4000:]}

@tool(name="github.create_repo", description="Create a GitHub repo under your account/org (requires GITHUB_TOKEN).")
def github_create_repo(args: dict):
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return {"error":"Set GITHUB_TOKEN in environment"}
    gh = Github(token)
    user = gh.get_user()
    name = args.get("name","infinity-new-repo")
    private = bool(args.get("private", True))
    repo = user.create_repo(name=name, private=private)
    return {"ok": True, "repo": repo.full_name, "url": repo.html_url}

@tool(name="github.commit_files", description="Commit multiple files to an existing repo (branch default=main).")
def github_commit_files(args: dict):
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return {"error":"Set GITHUB_TOKEN"}
    gh = Github(token)
    repo_full = args.get("repo")
    if not repo_full:
        return {"error":"repo required e.g. user/repo"}
    repo = gh.get_repo(repo_full)
    branch = args.get("branch","main")
    files = args.get("files", {})
    msg = args.get("message","Add files via Infinity")
    for path, content in files.items():
        try:
            existing = repo.get_contents(path, ref=branch)
            repo.update_file(path, msg, content, existing.sha, branch=branch)
        except Exception:
            repo.create_file(path, msg, content, branch=branch)
    return {"ok": True, "repo": repo_full, "branch": branch}

@tool(name="github.pull_request", description="Open a pull request from a branch.", requires_approval=False)
def github_pr(args: dict):
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return {"error":"Set GITHUB_TOKEN"}
    gh = Github(token)
    repo_full = args.get("repo")
    base = args.get("base","main")
    head = args.get("head")
    title = args.get("title","Infinity PR")
    body = args.get("body","")
    if not repo_full or not head:
        return {"error":"repo and head required"}
    repo = gh.get_repo(repo_full)
    pr = repo.create_pull(title=title, body=body, base=base, head=head)
    return {"ok": True, "url": pr.html_url, "number": pr.number}
