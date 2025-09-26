import argparse, requests, sys, os, json, soundfile as sf
import tempfile

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input_file", type=str, help="Audio file to transcribe (wav)")
    p.add_argument("--input_mic", action="store_true", help="Record from microphone (requires arecord/sox)")
    p.add_argument("--speak", action="store_true", help="Speak the answer")
    p.add_argument("--host", default="http://localhost:8000")
    ns = p.parse_args()

    # Acquire audio
    if ns.input_mic:
        print("Recording 5 seconds via sox (requires sox installed)...")
        os.system("sox -d -c 1 -r 16000 -b 16 temp.wav trim 0 5")
        path = "temp.wav"
    else:
        path = ns.input_file

    with open(path,"rb") as f:
        files = {"audio": (os.path.basename(path), f, "audio/wav")}
        r = requests.post(f"{ns.host}/api/transcribe", files=files)
    text = r.json().get("text","")
    print("You said:", text)

    payload = {"message": text, "tool_name": None, "args": {}, "speak": ns.speak}
    r2 = requests.post(f"{ns.host}/api/agent", json=payload)
    if ns.speak:
        open("reply.wav","wb").write(r2.content)
        print("Saved TTS to reply.wav")
    else:
        print(r2.json())

if __name__ == "__main__":
    main()
