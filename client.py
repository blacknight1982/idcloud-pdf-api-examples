"""Single-request client for the bundled, non-sensitive samples."""
import argparse
from getpass import getpass
from http.client import HTTPSConnection
import os
from pathlib import Path
import secrets

ROOT = Path(__file__).resolve().parent
HOST = "idcloud-pdf-to-structured-data.p.rapidapi.com"


def fetch(endpoint, sample, fixture):
    parser = argparse.ArgumentParser(description="Replay a sample or call RapidAPI once.")
    parser.add_argument("--live", action="store_true", help="Upload the sample using one request")
    live = parser.parse_args().live
    if not live:
        print("Offline replay from saved response")
        return (ROOT / fixture).read_bytes(), False

    pdf = (ROOT / sample).read_bytes()
    if not pdf.startswith(b"%PDF-") or len(pdf) > 5 * 1024**2:
        raise SystemExit("Expected a PDF up to 5 MiB.")
    key = (os.environ.get("RAPIDAPI_KEY") or getpass("RapidAPI key: ")).strip()
    if not key:
        raise SystemExit("A RapidAPI key is required.")
    boundary = secrets.token_hex(24)
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
            f'filename="{sample}"\r\nContent-Type: application/pdf\r\n\r\n').encode()
    body += pdf + f"\r\n--{boundary}--\r\n".encode()
    conn = HTTPSConnection(HOST, timeout=120)
    try:
        conn.request("POST", "/v1/" + endpoint, body, {
            "X-RapidAPI-Key": key, "X-RapidAPI-Host": HOST,
            "Content-Type": "multipart/form-data; boundary=" + boundary,
        })
        response = conn.getresponse()
        if response.status != 200:
            raise SystemExit(f"HTTP {response.status}. See troubleshooting in README.md")
        return response.read(), True
    finally:
        conn.close()


def save(name, data):
    folder = ROOT / "output"
    folder.mkdir(exist_ok=True)
    (folder / name).write_bytes(data)
    print("Saved output/" + name)
