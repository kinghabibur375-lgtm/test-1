from .registry import tool
import paramiko

@tool(name="deploy.ssh", description="Run a command on a remote server via SSH.", requires_approval=True)
def deploy_ssh(args: dict):
    host = args.get("host"); user = args.get("user"); cmd = args.get("cmd")
    keyfile = args.get("keyfile"); password = args.get("password")
    if not (host and user and cmd): return {"error":"host,user,cmd required"}
    client = paramiko.SSHClient(); client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    if keyfile: client.connect(hostname=host, username=user, key_filename=keyfile)
    else: client.connect(hostname=host, username=user, password=password)
    stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
    out, err = stdout.read().decode(), stderr.read().decode()
    rc = stdout.channel.recv_exit_status(); client.close()
    return {"returncode": rc, "stdout": out[-4000:], "stderr": err[-4000:]}
