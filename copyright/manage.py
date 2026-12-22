#!/usr/bin/env python3
"""Maintain and verify the exact-byte publication registry. No private key is stored here."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "copyright"
REG = DIR / "registry.json"
SIG = DIR / "registry.sig"
PUB = DIR / "public-key.pem"
FINGERPRINT = "8f1f7b689be6994272484ef3756e60c0631df0d6b2ae2b3bf164104118ff153c"
FILES = {"VNX-BOOK-2026-0001": "ebook.html", "VNX-BOOK-2026-0002": "so-tay-cong-dan-so-voi-ai.html"}

def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def key_check():
    der = run("openssl", "pkey", "-pubin", "-in", str(PUB), "-outform", "DER", stdout=subprocess.PIPE).stdout
    if hashlib.sha256(der).hexdigest() != FINGERPRINT:
        raise ValueError("Public key does not match the pinned VIONEX fingerprint.")

def read_registry():
    d = json.loads(REG.read_bytes())
    if d["schema"] != 1 or len(d["books"]) != len(FILES) or {x["id"]: x["file"] for x in d["books"]} != FILES:
        raise ValueError("Unexpected registry structure.")
    return d

def entries(refresh=False):
    d = read_registry()
    for book in d["books"]:
        raw = (ROOT / book["file"]).read_bytes()
        expected = hashlib.sha256(raw).hexdigest()
        if refresh:
            book["sha256"], book["bytes"] = expected, len(raw)
        elif (book["sha256"], book["bytes"]) != (expected, len(raw)):
            raise ValueError("SHA-256 or size mismatch: " + book["file"])
        print(book["id"], expected, len(raw))
    return d

def verify(signature):
    if signature.stat().st_size != 64:
        raise ValueError("Invalid Ed25519 signature length.")
    run("openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(PUB), "-rawin", "-in", str(REG), "-sigfile", str(signature))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check", "sign", "refresh"])
    parser.add_argument("--key", type=Path)
    parser.add_argument("--allow-unsigned", action="store_true")
    args = parser.parse_args()
    key_check()
    if args.action == "refresh":
        if SIG.exists():
            raise ValueError("Archive the old registry, signature and editions, then remove the active signature before refreshing.")
        d = entries(True)
        REG.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Updated hashes. Sign before claiming authenticity.")
        return
    entries()
    if args.action == "sign":
        if not args.key:
            parser.error("sign requires --key /path/outside/repository/private.pem")
        key = args.key.expanduser().resolve(strict=True)
        if key.is_relative_to(ROOT):
            raise ValueError("Private key must stay outside the repository.")
        with tempfile.TemporaryDirectory(prefix="vionex-sign-") as tmp:
            new_sig = Path(tmp) / "registry.sig"
            # OpenSSL prompts for an encrypted key's passphrase on the local terminal.
            run("openssl", "pkeyutl", "-sign", "-rawin", "-inkey", str(key), "-in", str(REG), "-out", str(new_sig))
            verify(new_sig)
            SIG.write_bytes(new_sig.read_bytes())
        print("Signature verified using the pinned public key.")
    elif SIG.exists():
        verify(SIG)
        print("Hashes and signature verified.")
    elif args.allow_unsigned:
        print("Draft only: hashes match; signature absent.")
    else:
        raise ValueError("Signature absent; not an authenticated release.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        print("Validation failed:", exc, file=sys.stderr)
        sys.exit(1)
