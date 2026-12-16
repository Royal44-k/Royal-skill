"""Build a level-matched A, pause, B listening reel from two local recordings."""

import argparse
import json
import math
import re
import secrets
import shutil
import subprocess
import tempfile
import wave
from contextlib import ExitStack, contextmanager
from pathlib import Path


RATE = 48000
CHANNELS = 2
SAMPLE_BYTES = 3


def audio_command(ffmpeg, *args):
    result = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-nostats", *map(str, args)],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace",
    )
    if result.returncode:
        raise ValueError(result.stderr.strip()[-1800:] or "FFmpeg failed.")
    return result.stderr


def excerpt(ffmpeg, source, start, frames, path):
    # Apply identical 5 ms fades to the audition boundaries before metering.
    fade = round(RATE * 0.005)
    filters = (
        f"aresample={RATE},atrim=end_sample={frames},"
        f"afade=t=in:ss=0:ns={fade},afade=t=out:ss={frames - fade}:ns={fade}"
    )
    audio_command(ffmpeg, "-v", "error", "-ss", start, "-i", source, "-map", "0:a:0",
                  "-af", filters, "-ac", CHANNELS, "-c:a", "pcm_s24le", path)
    with wave.open(str(path), "rb") as wav:
        if wav.getnframes() != frames:
            raise ValueError(f"{source.name} is too short from {start:g}s. Choose an earlier start or shorter excerpt.")

    log = audio_command(ffmpeg, "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-")
    match = re.search(r'\{\s*"input_i".*?\}', log, re.DOTALL)
    if not match:
        raise ValueError("This FFmpeg build did not return loudnorm input measurements.")
    reading = json.loads(match.group())
    level, peak = float(reading["input_i"]), float(reading["input_tp"])
    if not all(map(math.isfinite, (level, peak))):
        raise ValueError(f"No measurable programme loudness in {source.name} at {start:g}s.")
    return level, peak


@contextmanager
def new_output(path):
    stream = path.open("xb")
    try:
        with stream:
            yield stream
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def build(args):
    if not all(math.isfinite(n) for n in (args.start_a, args.start_b, args.seconds, args.gap)):
        raise ValueError("All times must be finite.")
    if min(args.start_a, args.start_b, args.gap) < 0 or args.seconds < 1:
        raise ValueError("Use nonnegative start/gap values and at least one second of audio.")
    if args.output.suffix.lower() != ".wav":
        raise ValueError("Choose a .wav output path.")
    if args.output.exists():
        raise ValueError(f"Output already exists: {args.output}")
    if args.blind_key and (args.blind_key.exists() or args.blind_key.resolve() == args.output.resolve()):
        raise ValueError("Choose a separate, new file for the blind key.")
    if not all(p.is_file() for p in (args.a, args.b)):
        raise ValueError("Both inputs must be existing local audio or video files.")
    if not shutil.which(args.ffmpeg):
        raise ValueError("FFmpeg was not found. Set --ffmpeg to its executable path.")

    frames = round(args.seconds * RATE)
    gap_frames = round(args.gap * RATE)
    with tempfile.TemporaryDirectory() as work:
        paths = [Path(work) / name for name in ("a.wav", "b.wav")]
        readings = [excerpt(args.ffmpeg, source, start, frames, path)
                    for source, start, path in zip((args.a, args.b), (args.start_a, args.start_b), paths)]
        # Match to the quieter take, or lower both if the -1 dBTP preview ceiling requires it.
        target = min(min(level, level - peak - 1) for level, peak in readings)
        clips = []
        for path, (level, _) in zip(paths, readings):
            clip = path.with_suffix(".pcm")
            audio_command(args.ffmpeg, "-v", "error", "-i", path, "-af",
                          f"volume={target - level:.6f}dB", "-f", "s24le", clip)
            if clip.stat().st_size != frames * CHANNELS * SAMPLE_BYTES:
                raise ValueError("Unexpected output frame count.")
            clips.append(clip)

        order = [0, 1]
        if args.blind_key and secrets.randbelow(2):
            order.reverse()
        with ExitStack() as outputs:
            dest = outputs.enter_context(new_output(args.output))
            if args.blind_key:
                reveal = outputs.enter_context(new_output(args.blind_key))
                sources, starts = (args.a, args.b), (args.start_a, args.start_b)
                for label, i in zip("XY", order):
                    reveal.write(f"{label} = {'AB'[i]} | {sources[i].name} @ {starts[i]:g}s\n".encode("utf-8"))
            with wave.open(dest, "wb") as out:
                out.setparams((CHANNELS, SAMPLE_BYTES, RATE, 0, "NONE", "not compressed"))
                for position, i in enumerate(order):
                    if position:
                        remaining = gap_frames
                        while remaining:
                            count = min(RATE, remaining)
                            out.writeframesraw(bytes(count * CHANNELS * SAMPLE_BYTES))
                            remaining -= count
                    with clips[i].open("rb") as src:
                        while chunk := src.read(96 * 1024):
                            out.writeframesraw(chunk)

    if not args.blind_key:
        for label, (level, peak) in zip("AB", readings):
            print(f"{label}: input {level:.2f} LUFS, {peak:.2f} dBTP, applied {target - level:+.2f} dB")
    second = "Y" if args.blind_key else "B"
    print(f"{second} starts at {(frames + gap_frames) / RATE:.3f}s. WAV: {args.output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a", type=Path)
    parser.add_argument("b", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start-a", type=float, default=0)
    parser.add_argument("--start-b", type=float, default=0)
    parser.add_argument("--seconds", type=float, default=12)
    parser.add_argument("--gap", type=float, default=0.75)
    parser.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    parser.add_argument("--blind-key", type=Path, help="Randomize the pair and write the reveal to this separate new file.")
    try:
        build(parser.parse_args())
    except (OSError, ValueError, wave.Error) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
