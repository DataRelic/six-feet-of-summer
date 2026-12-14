"""Restore the single, hash-locked performance. Never replace an owner's file."""

from hashlib import sha256
from pathlib import Path
import sys
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'film'))
from music import AUDIO_HASH, AUDIO_URL, RECORDING, verify_audio


if __name__ == '__main__':
    if not RECORDING.exists():
        url = Request(
            AUDIO_URL,
            headers={
                'User-Agent': 'SixFeetOfSummer/1.0 (https://github.com/DataRelic; Blender production)'
            },
        )
        with urlopen(url, timeout=45) as download:
            data = download.read(4 * 1024 * 1024)
        if sha256(data).hexdigest() != AUDIO_HASH:
            raise ValueError('Download does not match the take. No file was saved.')
        RECORDING.parent.mkdir(exist_ok=True)
        with RECORDING.open('xb') as destination:
            destination.write(data)
    verify_audio()
    print('Harrison • RV 315 III | File verified')
