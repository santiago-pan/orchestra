"""Install the selected, pinned VSCO 2 CE, Karoryfer x bigcat, Iowa and audience recordings. No system dependencies beyond curl."""
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
CATALOG = json.loads((ROOT / "samples.json").read_text())
URL = "https://raw.githubusercontent.com/sgossner/VSCO-2-CE/" + CATALOG["revision"] + "/"
CELLO = "https://raw.githubusercontent.com/sfzinstruments/karoryfer-bigcat.cello/6fd75fbfc1dbb3109bf26220ba1adea46188a18b/"
VCSL = "https://raw.githubusercontent.com/sgossner/VCSL/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e/"

# Audiences recorded by Beeld en Geluid, CC BY-SA 3.0. Path on Wikimedia Commons and SHA-1.
AUDIENCE = {
    "opening.ogg": ("f/f6/Concertgebouw_Amsterdam%2C_beginapplaus_en_geroezemoes_-_SoundCloud_-_Beeld_en_Geluid.ogg", "0a92261ff61569c783e287e70f8e2a76c0d85cfd"),
    "closing.ogg": ("5/5b/Concertgebouw_Amsterdam%2C_slotapplaus_en_geroezemoes_-_SoundCloud_-_Beeld_en_Geluid.ogg", "9ab9a72380a2fa057946c3b69df421c0c72a6af4"),
}

def audience(item):
    name, (path, sha) = item
    dest = ROOT / "samples/Audience" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = dest.read_bytes() if dest.exists() else subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--retry-delay", "8", "--max-time", "120", "-A", "sampler-research/1.0",
         "https://upload.wikimedia.org/wikipedia/commons/" + path])
    if hashlib.sha1(data).hexdigest() != sha:
        raise ValueError(f"Unexpected data for {name}")
    if not dest.exists():
        dest.write_bytes(data)
        print(name, flush=True)

def scale(item):
    filename, group = item
    dest = ROOT / 'samples' / 'Scales' / filename
    if not dest.resolve().is_relative_to((ROOT/'samples/Scales').resolve()):
        raise ValueError(filename)
    dest.parent.mkdir(parents=True,exist_ok=True)
    url = "https://theremin.music.uiowa.edu/" + quote(group['path'])
    data = dest.read_bytes() if dest.exists() else subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-time", "65", url])
    if hashlib.sha256(data).hexdigest() != group["sha256"]:
        raise ValueError(f"Unexpected data for {filename}")
    if not dest.exists():
        dest.write_bytes(data)
        print(filename,flush=True)

def download(item):
    path, sha = item
    dest = ROOT / "samples" / path
    if not dest.resolve().is_relative_to((ROOT / "samples").resolve()):
        raise ValueError(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if path.startswith("Iowa/"):
        base = "https://theremin.music.uiowa.edu/sound%20files/MIS%20Pitches%20-%202014/Strings/"
        url = base + quote(path[5:])
    elif path.startswith("Karoryfer/"):
        url = CELLO + quote(path[10:])
    elif path.startswith("Chordophones/"):
        url = VCSL + quote(path)
    else:
        url = URL + quote(path)
    data = dest.read_bytes() if dest.exists() else subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-time", "65", url])
    if sha and hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != sha:
        raise ValueError(f"Unexpected data for {path}")
    if not dest.exists():
        dest.write_bytes(data)
        print(path, flush=True)

if __name__ == "__main__":
    files = [(path, sha) for group in CATALOG["instruments"].values() for _, path, sha in group]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(download, [("LICENSE", None), ("Readme.txt", None)] + files))
        winds = json.loads((ROOT / "winds.json").read_text())
        list(pool.map(scale, winds.items()))
        list(pool.map(audience, AUDIENCE.items()))
    print(f"Verified {len(files)} individual recordings and {len(winds)} scales and {len(AUDIENCE)} audiences")
