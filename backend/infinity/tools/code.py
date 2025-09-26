from .registry import tool
import subprocess, tempfile, os, sys, textwrap, json, shlex, time, psutil

SANDBOX_TIMEOUT = 10  # seconds
MAX_OUTPUT = 100_000  # 100 KB

def _run(cmd, input_bytes=None, cwd=None, timeout=SANDBOX_TIMEOUT):
    try:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=cwd)
        out, err = p.communicate(input=input_bytes, timeout=timeout)
        out = out[:MAX_OUTPUT]; err = err[:MAX_OUTPUT]
        return {"returncode": p.returncode, "stdout": out.decode("utf-8", errors="ignore"), "stderr": err.decode("utf-8", errors="ignore")}
    except subprocess.TimeoutExpired:
        try:
            p.kill()
        except Exception:
            pass
        return {"returncode": -1, "stdout": "", "stderr": "Timeout"}

@tool(name="code.python.run", description="Run a short Python script in a constrained subprocess.")
def code_python_run(args: dict):
    code = args.get("code","")
    if not code:
        return {"error":"code required"}
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "main.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        return _run([sys.executable, path])

@tool(name="code.shell.run", description="Run a short shell command (Linux). Requires approval.", requires_approval=True)
def code_shell_run(args: dict):
    cmd = args.get("cmd","")
    if not cmd:
        return {"error":"cmd required"}
    return _run(["bash","-lc", cmd])

@tool(name="code.cxx.compile", description="Try to compile and run C/C++ if compiler available.", requires_approval=True)
def code_cxx_compile(args: dict):
    code = args.get("code","")
    std = args.get("std","c++17")
    if not code:
        return {"error":"code required"}
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "main.cpp")
        exe = os.path.join(td, "a.out")
        with open(src,"w",encoding="utf-8") as f:
            f.write(code)
        comp = _run(["bash","-lc", f"g++ -std={std} -O2 -pipe -static -s {shlex.quote(src)} -o {shlex.quote(exe)}"])
        if comp["returncode"] != 0:
            return {"stage":"compile","result":comp}
        runr = _run([exe])
        return {"stage":"run","compile":comp,"result":runr}
