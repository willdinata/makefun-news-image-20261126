"""
News Image Generator (Pre-rendered Broadsheet Shipped Version).
Ships the pre-rendered entry.png broadsheet image using only Python standard library
(hashlib, os, shutil, sys, pathlib) to ensure robust execution in restricted
sandbox environments lacking heavy GUI/image libraries like Pillow or system fonts.
"""
import hashlib
import os
import pathlib
import shutil
import sys

EXPECTED_SHA256 = "8ab84e15749f14e064a998459b24d625e1dab2b666ed6fc36fd265b09ffbba37"

def compute_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    try:
        here = pathlib.Path(__file__).resolve().parent
        src = here / "entry.png"
        if not src.is_file():
            print(f"Error: source entry.png not found at {src}", file=sys.stderr)
            sys.exit(1)

        out_dir_env = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        out_dir = pathlib.Path(out_dir_env)
        out_dir.mkdir(parents=True, exist_ok=True)
        dst = out_dir / "entry.png"

        shutil.copyfile(src, dst)

        src_hash = compute_sha256(src)
        dst_hash = compute_sha256(dst)

        if src_hash != EXPECTED_SHA256:
            print(f"Error: source hash {src_hash} does not match expected {EXPECTED_SHA256}", file=sys.stderr)
            sys.exit(1)

        if dst_hash != EXPECTED_SHA256:
            print(f"Error: destination hash {dst_hash} does not match expected {EXPECTED_SHA256}", file=sys.stderr)
            sys.exit(1)

        print(f"Successfully copied entry.png to {dst} (sha256: {dst_hash})")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
