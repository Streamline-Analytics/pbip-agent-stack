#!/usr/bin/env python3
"""Public leak gate.

Structural scans (UUIDs, secret shapes, emails, IPs, private-key files) plus a
hashed deny-list. The deny-list stores SHA-256 of lowercase tokens — not the
tokens — so this file cannot publish a roster of private identifiers.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# SHA-256 of lowercase private tokens. Do not add plaintext next to these.
DENY_SHA256 = {
    "12a48a736377cbad871fbd582e087e525a5e549f5677afc7a9d780969e18f4d7",
    "6a62362c11e91c9f8205c47bbb30833a257c979f663b9a73d3c814ce228fe3dd",
    "4ca287007b81e94e737ecbc887d61bff9ef694a9a822f9cf30372f63a4b6ace3",
    "30356b3fa345b99c6e2cee324531cced73c73c169b97872ec2d22fe8d34d717f",
    "3b58987bda9d71e8b63f146fad22ea921b3c84b9a733c711a854c7f6dd78b2d3",
    "b517c399dc30b1c812110a57febef91e97e4607e5d754dab40ab533adb2d45f8",
    "bc1bad096c23c16c5ea316868792d54acaba9e4f229480bff18e50313dc7c90a",
    "fbb16e8cdeeadd5ecb52b2f74f4e5d69cb8215096f198e41c6c46bb0dd1d534f",
    "f73f5e98c7797d35810a8f583b8e6ebcd7b547c3ad2c2d35fda6271f78e0b6af",
    "a77fb81d946f679bf9c224e46567dc93b55e0c2b0f574f833378c1023cecc300",
    "5e75ae925f527b3fadf4d2e68113617d6f43e27b377deea0a235c4359344cdb3",
    "9a63d31c44a10a3de7ac053527efbb095a6286b4cfc6601be207133ead044289",
    "e3fb3aeedad2aa8ff7e9f2f3076b323cf935ef780c8f6355b2e2fee2cc73ee3f",
    "9530d2d696006254d552d4164dfee79eb573da4643a2f9aeb63363376b8350fe",
    "93b711110fd030f551662f1a243ee7a37a97b2b752066d9b548be86251d35058",
    "a06abac6bff9a90aa096304d4b38f1e292d8289540586a1a38dc61c155c6eaa9",
    "bf9ce1a448068e0c628774a4aa5dceebd278b3caf63fdb8f671d87cbd1deabfb",
    "3cd3efc3c6fa5d48cdf6d7c007ee60a732bcdee08e9d5418b5938f3ef44db4f5",
    "2eae72be38578ca2cea9446ae0c2145846b66adf92f32358b667e18ad80f7119",
    "009ff7e3a010b584b96796d58d5ca192af9601c296a8fd23f1d82c199a88a988",
    "a73a05dd147188d103dce17751b462a217a1631764c4749793209819548f9db8",
    "46bbd101d4adebc2c09a5ebf74cc18074b9fd04beb7246ad8fce86bd85ac6c2e",
    "6b8dd924d10e274d76e07b986d9ea21ccb86628dc3ec3165fe622663b84e409b",
    "9d721dca7f6b98f01b6160cabe4b8cda3eb57881f14d9c56ea2a04c49bbd55dc",
    "6beaea32da76f0794a404280827dee951a30187e6d48afec6b2867b5cad9433c",
    "0b0db205d7cf3c97cf59fdf79f69b8bbaf1e85c20f550557fe8b634a14950280",
    "e74092cd96ba18a8cd10d723c20853e9b3de045d2b30092c7822df6375af6b91",
    "e14124c5890d4b0df35ab9b851d7648777c4b641b5e035e5562b2209713ac8d1",
    "5136b7dd95669ba76b05f142da9767d651c0e9e6bbc4cfcd9eb14f26cb59ca1b",
    "a09ca2b2ad6ad9d48a84984894c4bbc491fc44a158f071b9ed185971d9b0500d",
    "5e075a20de9e84e421aafbbf6dc1d4369602f2697d924e64a99ca6f4dd4adcf5",
    "a50e1c0e194982a186271cba5bd5a5da4c1fc0754a90e2139b4b27e6e6cff5d2",
    "8e61f5ef2db958f366119c2548fefa38b93773a09780c02c7e2fa968e8b1d1c2",
    "e8c084582217f1c8aea2fe5ca73c8248c7e53a3dc1e0496f35b1bdf20d787de2",
}

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
SKIP_NAMES = {".ds_store"}

UUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
SECRET_RE = re.compile(r"sk-|ghp_|xoxb-|xoxp-|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
USERS_RE = re.compile(r"/Users/(?!someone/|\.\.\.)")
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{2,}")

ALLOWED_IPV4 = {"127.0.0.1", "0.0.0.0", "255.255.255.255"}


def sha256_token(s: str) -> str:
    return hashlib.sha256(s.lower().encode("utf-8")).hexdigest()


def iter_files() -> list[Path]:
    out: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.name.lower() in SKIP_NAMES:
            continue
        out.append(p)
    return out


def main() -> int:
    fail = 0
    files = iter_files()

    print("== hashed deny-list ==")
    hashed_hits = 0
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"FAIL: cannot read {path.relative_to(ROOT)}: {e}")
            fail = 1
            continue
        rel = path.relative_to(ROOT)
        for m in TOKEN_RE.finditer(text):
            tok = m.group(0)
            digest = sha256_token(tok)
            if digest in DENY_SHA256:
                print(f"FAIL: hashed deny-list hit in {rel} (token redacted)")
                hashed_hits += 1
                fail = 1
                break
    if hashed_hits == 0:
        print("hashed deny-list: ok")

    print("== UUID literals ==")
    uuid_fail = 0
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = str(path.relative_to(ROOT))
        for m in UUID_RE.finditer(text):
            line = text[: m.start()].count("\n") + 1
            ctx = text[max(0, m.start() - 40) : m.start()]
            if "GUID_RE" in ctx or "uuid" in ctx.lower() and "compile" in text.lower():
                # Allow the documented UUID *pattern* in validate_pbip.py.
                if path.name == "validate_pbip.py" and "GUID_RE" in text:
                    continue
            if path.name in {"leak_scan.py", "leak-scan.sh"}:
                continue
            print(f"FAIL: UUID literal {rel}:{line}")
            uuid_fail += 1
            fail = 1
    if uuid_fail == 0:
        print("UUID scan: ok")

    print("== secret-shape / email / IP / checkout path ==")
    for path in files:
        if path.name in {"leak_scan.py", "leak-scan.sh"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(ROOT)
        if SECRET_RE.search(text):
            print(f"FAIL: secret-shaped token in {rel}")
            fail = 1
        if EMAIL_RE.search(text):
            print(f"FAIL: email address in {rel}")
            fail = 1
        for m in IPV4_RE.finditer(text):
            ip = m.group(0)
            if ip in ALLOWED_IPV4:
                continue
            if ip.startswith("0.") or ip.startswith("255."):
                continue
            # Skip dotted versions like 2.0.0 in schema strings — require first octet 1-223
            # and not looking like a semver (we already matched 4 octets).
            print(f"FAIL: IPv4 in {rel}: {ip}")
            fail = 1
        if USERS_RE.search(text):
            print(f"FAIL: absolute checkout path in {rel}")
            fail = 1
        if path.suffix == ".pem" or path.name.endswith(".pem"):
            print(f"FAIL: pem file {rel}")
            fail = 1

    pems = [p for p in files if p.suffix == ".pem"]
    if pems:
        fail = 1

    if fail:
        print("LEAK-SCAN FAILED")
        return 1
    print("CLEAN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
