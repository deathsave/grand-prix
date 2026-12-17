# /// script
# requires-python = ">=3.12"
# dependencies = ["ruamel.yaml"]
# ///
"""Slightly distort and bitcrush the voice call outs (then de-ess
them so the crunch isn't harsh), then normalize them all to the same
loudness (--lufs) with a light peak limiter (--ceiling).

Synth call outs listed in misc/voice-callouts.yaml are skipped: they
are made from text (with this same crush) by scripts/voice_callout.py.

Processes every other .ogg in assets/sounds/voice from an untouched copy
of the same name in misc/voice-originals (made automatically the first
time a file is seen), so running it again re-crushes from the originals instead of
stacking the effect. Tweak the settings and re-run as often as you like.

Examples:

  uv run scripts/voice_crush.py                      # crush all voice audio
  uv run scripts/voice_crush.py --preview jackpot    # hear one (before, then after)
  uv run scripts/voice_crush.py --bits 6 --drive 9   # crunchier
  uv run scripts/voice_crush.py --deess 0.8          # tame more sibilance
  uv run scripts/voice_crush.py --lufs -14           # all of them louder
  uv run scripts/voice_crush.py extra_ball      # only matching files
  uv run scripts/voice_crush.py --restore            # put the originals back

Needs ffmpeg (brew install ffmpeg). --preview plays with afplay (macOS).
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_DIR = os.path.join(ROOT, "assets", "sounds", "voice")
# Kept outside of assets/ so the game doesn't load them too
ORIGINALS_DIR = os.path.join(ROOT, "misc", "voice-originals")
# Synth call outs made from text by scripts/voice_callout.py (which applies
# this same crush itself), so they're skipped here
CALLOUTS = os.path.join(ROOT, "misc", "voice-callouts.yaml")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Slightly distort and bitcrush the voice audio.",
        epilog="Originals are kept in misc/voice-originals.")
    parser.add_argument("match", nargs="*",
        help="only files (in assets/sounds/voice) whose name contains "
             "one of these")
    parser.add_argument("--bits", type=float, default=12,
        help="bit depth to crush to (lower is crunchier, default 12)")
    parser.add_argument("--mix", type=float, default=0.2,
        help="how much of the crushed signal to mix in, 0-1 (default 0.2)")
    parser.add_argument("--drive", type=float, default=3,
        help="dB of gain into the soft clipper (more is more "
             "distorted, default 3)")
    parser.add_argument("--downsample", type=int, default=1,
        help="hold each sample this many times for a lo-fi rate "
             "reduction (1 is off, default 1)")
    parser.add_argument("--deess", type=float, default=0.6,
        help="de-esser intensity to soften harsh highs and esses, "
             "0-1 (0 is off, default 0.6)")
    parser.add_argument("--lufs", type=float, default=-15,
        help="loudness to normalize every call out to, in LUFS "
             "(default -15)")
    parser.add_argument("--ceiling", type=float, default=-1,
        help="peak limiter ceiling in dBFS (default -1)")
    parser.add_argument("--preview", action="store_true",
        help="play the first matching file before and after (no changes)")
    parser.add_argument("--dry-run", action="store_true",
        help="list the files that would be processed")
    parser.add_argument("--restore", action="store_true",
        help="copy the originals back over the voice audio")
    return parser


def parse_args():
    return build_parser().parse_args()


def callout_files():
    """Files scripts/voice_callout.py makes (<name>.ogg)."""
    if not os.path.exists(CALLOUTS):
        return set()
    from ruamel.yaml import YAML
    with open(CALLOUTS) as f:
        config = YAML(typ="safe").load(f) or {}
    return {f"{name}.ogg" for name in config.get("callouts") or {}}


def voice_files(matches):
    files = []
    skip = callout_files()
    for root, _, names in os.walk(VOICE_DIR):
        for name in names:
            if not name.endswith(".ogg"):
                continue
            rel = os.path.relpath(os.path.join(root, name), VOICE_DIR)
            if rel in skip:
                continue
            if not matches or any(m in rel for m in matches):
                files.append(rel)
    return sorted(files)


def original_for(rel):
    """Path of the untouched copy, making it on first sight."""
    original = os.path.join(ORIGINALS_DIR, rel)
    if not os.path.exists(original):
        os.makedirs(os.path.dirname(original), exist_ok=True)
        shutil.copy2(os.path.join(VOICE_DIR, rel), original)
    return original


def audio_filter(args):
    # drive into a soft clipper (warm distortion), back the level
    # off again, blend in a bitcrushed copy, then de-ess the harsh
    # highs (esses and crusher fizz) the first two add
    filters = [
        f"volume={args.drive}dB",
        "asoftclip=type=tanh",
        f"volume={-args.drive / 2}dB",
        f"acrusher=bits={args.bits}:mix={args.mix}:mode=log"
        f":samples={args.downsample}:aa=1",
    ]
    if args.deess > 0:
        filters.append(f"deesser=i={args.deess}:m=0.5:f=0.5")
    return ",".join(filters)


def ffmpeg(*args):
    result = subprocess.run(["ffmpeg", "-v", "error", "-y", *args],
        capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())


def loudness(path):
    """Integrated loudness in LUFS (None if too short or quiet)."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
        "-af", "ebur128", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    if not found or float(found[-1]) < -60:
        return None
    return float(found[-1])


def level_filter(gain, args):
    """Normalize by `gain` dB, then lightly limit the peaks."""
    ceiling = 10 ** (args.ceiling / 20)
    return (f"volume={gain:.2f}dB,"
        f"alimiter=limit={ceiling:.3f}:attack=5:release=50:level=disabled")


def crush(source, dest, args):
    """Crush `source`, normalize and limit it, and encode it to `dest`."""
    # write next to dest then swap in, so a failure never
    # leaves a half written file in the game
    tmp = dest + ".tmp.ogg"
    with tempfile.TemporaryDirectory() as work:
        crushed = os.path.join(work, "crushed.wav")
        try:
            ffmpeg("-i", source, "-af", audio_filter(args), crushed)
            measured = loudness(crushed)
            gain = 0 if measured is None else args.lufs - measured
            ffmpeg("-i", crushed, "-af", level_filter(gain, args),
                # match scripts/mp3_to_ogg.sh
                "-ac", "2", "-c:a", "vorbis", "-strict", "-2", "-q:a", "5",
                tmp)
        except RuntimeError:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise
    os.replace(tmp, dest)


def preview(rel, args):
    original = original_for(rel)
    with tempfile.TemporaryDirectory() as tmp:
        crushed = os.path.join(tmp, "crushed.ogg")
        crush(original, crushed, args)
        for label, path in [("before", original), ("after", crushed)]:
            print(f"{label}: {rel}")
            subprocess.run(["afplay", path])


def main():
    args = parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found (brew install ffmpeg)")

    files = voice_files(args.match)
    if not files:
        sys.exit("no matching voice audio")

    if args.dry_run:
        print("\n".join(files))
        print(f"{len(files)} files")
        return

    if args.preview:
        preview(files[0], args)
        return

    if args.restore:
        restored = 0
        for rel in files:
            original = os.path.join(ORIGINALS_DIR, rel)
            if os.path.exists(original):
                shutil.copy2(original, os.path.join(VOICE_DIR, rel))
                restored += 1
        print(f"restored {restored} of {len(files)} files")
        return

    def run(rel):
        crush(original_for(rel), os.path.join(VOICE_DIR, rel), args)
        return rel

    print(f"crushing {len(files)} files "
          f"(bits {args.bits}, mix {args.mix}, drive {args.drive}dB, "
          f"downsample {args.downsample}, deess {args.deess}, "
          f"{args.lufs} LUFS, ceiling {args.ceiling}dB)")
    failed = []
    with ThreadPoolExecutor() as pool:
        futures = {pool.submit(run, rel): rel for rel in files}
        for future, rel in futures.items():
            try:
                future.result()
            except RuntimeError as error:
                failed.append(rel)
                print(f"failed: {rel}\n  {error}", file=sys.stderr)
    print(f"done ({len(files) - len(failed)} crushed, "
          f"{len(failed)} failed)")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
