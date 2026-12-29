"""Create local xdelta patches and verify them against the source image."""
from archive import SOURCE, WORK, open_disc
from build import TARGET
from hashlib import sha1
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile


def patch(image):
    program = os.getenv("GBC_XDELTA") or shutil.which("xdelta3") or r"D:\Repo\SRWZTrans\xdelta3.exe"
    filename = image.with_suffix(".xdelta")
    with open_disc() as source, open_disc(image) as expected:
        print(image.name, sha1(expected).hexdigest(), flush=True)
        if "--write" not in sys.argv:
            return
        with tempfile.TemporaryDirectory(dir=WORK) as temp:
            delta = Path(temp) / "patch.xdelta"
            copy = Path(temp) / "check.iso"
            subprocess.run([program, "-e", "-s", SOURCE, image, delta], check=True)
            subprocess.run([program, "-d", "-s", SOURCE, delta, copy], check=True)
            with open_disc(copy) as decoded:
                if sha1(decoded).digest() != sha1(expected).digest():
                    raise ValueError("Patch round trip failed")
            delta.replace(filename)
        print("Verified",filename.name,filename.stat().st_size,flush=True)


if __name__=="__main__":
    patch(TARGET)
