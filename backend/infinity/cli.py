import argparse, requests, sys, os, json

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--text", type=str, help="Message to Infinity")
    p.add_argument("--tool", type=str, help="Run a tool, e.g., web.search")
    p.add_argument("--args", type=str, default="{}", help="JSON args for tool")
    p.add_argument("--speak", action="store_true", help="Return audio")
    p.add_argument("--host", default="http://localhost:8000")
    ns = p.parse_args()

    payload = {"message": ns.text or "", "tool_name": ns.tool, "args": json.loads(ns.args), "speak": ns.speak}
    r = requests.post(f"{ns.host}/api/agent", json=payload)
    if ns.speak:
        open("reply.wav","wb").write(r.content)
        print("Saved audio to reply.wav")
    else:
        print(r.json())

if __name__ == "__main__":
    main()
