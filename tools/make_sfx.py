"""Synthesise the game's sound effects as OGG Vorbis files.

Run once with ``uv run python tools/make_sfx.py``. Output lands in
``assets/sfx``. Files are generated, not hand-authored, so the repo stays
text-only apart from the committed ``.ogg`` results.

Encoding uses ffmpeg. The native Vorbis encoder is used when libvorbis is
absent, which keeps the script working on a stock Homebrew ffmpeg.
"""

import math
import os
import struct
import subprocess
import tempfile
import wave

SR = 44100
OUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx"
)


def _envelope(i, n, attack=0.01, release=0.6):
    t = i / n
    a = min(1.0, t / attack) if attack > 0 else 1.0
    r = math.exp(-release * 3.0 * t) if t > 0.05 else math.exp(-release * 0.15)
    return a * r


def sine_sweep(start_hz, end_hz, seconds, release=6.0):
    n = int(SR * seconds)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / n
        freq = start_hz + (end_hz - start_hz) * t
        phase += 2 * math.pi * freq / SR
        samples.append(math.sin(phase) * math.exp(-release * t))
    return samples


def noise(seconds, release=5.0, smoothing=0.35, seed=1):
    rng = _Lcg(seed)
    n = int(SR * seconds)
    samples = []
    previous = 0.0
    for i in range(n):
        t = i / n
        white = rng.next() * 2 - 1
        previous = previous * smoothing + white * (1 - smoothing)
        samples.append(previous * math.exp(-release * t))
    return samples


def tone(freq, seconds, release=2.5):
    n = int(SR * seconds)
    return [
        math.sin(2 * math.pi * freq * i / SR) * math.exp(-release * i / n)
        for i in range(n)
    ]


def sequence(*chunks):
    out = []
    for chunk in chunks:
        out.extend(chunk)
    return out


class _Lcg:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFF

    def next(self):
        self.state = (1103515245 * self.state + 12345) & 0x7FFFFFFF
        return self.state / 0x7FFFFFFF


def write_wav(path, samples, gain=0.5):
    with wave.open(path, "w") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SR)
        frames = bytearray()
        for sample in samples:
            value = int(max(-1.0, min(1.0, sample * gain)) * 32767)
            frames += struct.pack("<h", value)
        handle.writeframes(bytes(frames))


def encode_ogg(wav_path, ogg_path):
    """Prefer libopus (browser-friendly Ogg), fall back through other encoders."""
    attempts = (
        ["-c:a", "libopus", "-b:a", "96k"],
        ["-c:a", "libvorbis"],
        ["-c:a", "vorbis", "-strict", "-2"],
    )
    last_error = b""
    for codec in attempts:
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                wav_path,
                *codec,
                ogg_path,
            ],
            check=False,
            capture_output=True,
        )
        if result.returncode == 0 and os.path.getsize(ogg_path) > 0:
            return
        last_error = result.stderr
    raise RuntimeError(
        f"could not encode {wav_path}: {last_error.decode(errors='replace')}"
    )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    effects = {
        "fire": sine_sweep(1500, 420, 0.13, release=7.0),
        "boom_large": noise(0.55, release=4.0, smoothing=0.15, seed=7),
        "boom_small": noise(0.22, release=8.0, smoothing=0.45, seed=3),
        "thrust": noise(0.16, release=6.0, smoothing=0.7, seed=11),
        "wave": sequence(tone(659, 0.22, 3.0), tone(988, 0.34, 2.5)),
        "game_over": sequence(
            tone(392, 0.28, 1.2), tone(294, 0.28, 1.2), tone(196, 0.6, 1.0)
        ),
    }
    for name, samples in effects.items():
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = tmp.name
        try:
            write_wav(wav_path, samples)
            ogg_path = os.path.join(OUT_DIR, f"{name}.ogg")
            encode_ogg(wav_path, ogg_path)
            print(f"wrote {ogg_path} ({os.path.getsize(ogg_path)} bytes)")
        finally:
            os.unlink(wav_path)


if __name__ == "__main__":
    main()
