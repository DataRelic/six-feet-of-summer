"""Restore the garden scans, surface maps and end-title typefaces, with file digests."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import md5, sha256
import json
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
ASSETS = json.loads((ROOT / "film/haven.json").read_text(encoding="utf-8"))
TYPE = (
    "https://raw.githubusercontent.com/google/fonts/"
    "28bc5f04830e4c1355ed94d407e545c36f412a9e/ofl/cormorantgaramond/"
)
FACES = {
    "CormorantGaramond[wght].ttf": (
        1195560,
        "b20b7d9626dd956b2c5e558692ad328b1f19e3275e2782db4fa07670d83f35e0",
    ),
    "CormorantGaramond-Italic[wght].ttf": (
        715644,
        "0f48ea6abb2084537854f7174c470991a463b13036309e3b50a81511611c530d",
    ),
    "OFL.txt": (4387, "60700d351cac4650c51f3f9db318d2a420f8b45052dba2715eb5fec41f0f6956"),
}


def matches(path, item):
    if not path.is_file() or path.stat().st_size != item['size']:
        return False
    if 'sha256' in item:
        return sha256(path.read_bytes()).hexdigest() == item['sha256']
    return md5(path.read_bytes(), usedforsecurity=False).hexdigest() == item['md5']


def fetch(job):
    path, item = job
    if matches(path, item):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".download")
    req = Request(item["url"], headers={"User-Agent": "SixFeetOfSummer/1.0 (Blender asset restoration)"})
    for n in range(4):
        try:
            with urlopen(req, timeout=60) as response:
                tmp.write_bytes(response.read())
            if not matches(tmp, item):
                raise ValueError(f"Digest mismatch on {item['url']}")
            tmp.replace(path)
            print(f"Restored {path.relative_to(ROOT)}", flush=True)
            return
        except (OSError, ValueError):
            if n == 3:
                raise
            sleep(2**n)


def restore():
    files = [
        (ROOT / "local-media/haven" / key / filename, item)
        for key, asset in ASSETS.items()
        for filename, item in asset['files'].items()
    ]
    files += [
        (ROOT / "local-media/type" / filename, {'size': size, 'sha256': digest, 'url': TYPE + filename})
        for filename, (size, digest) in FACES.items()
    ]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch, files))
    print(f"{len(files)} assets checked")


if __name__ == "__main__":
    restore()
