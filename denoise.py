#!/usr/bin/env python3
"""Noise floor reduction for piano recordings."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

import numpy as np
import noisereduce as nr
import soundfile as sf
from pydub import AudioSegment


def load_audio(path: Path) -> Tuple[np.ndarray, int]:
    segment = AudioSegment.from_file(path)
    samples = np.array(segment.get_array_of_samples())
    if segment.channels > 1:
        samples = samples.reshape((-1, segment.channels))
    samples = samples.astype(np.float32)
    max_val = float(1 << (8 * segment.sample_width - 1))
    if max_val > 0:
        samples /= max_val
    return samples, segment.frame_rate


def reduce_noise(
    audio: np.ndarray,
    sample_rate: int,
    noise_duration: float,
    prop_decrease: float,
    stationary: bool,
) -> np.ndarray:
    noise_samples = int(sample_rate * noise_duration)
    if noise_samples <= 0 or noise_samples > len(audio):
        noise_samples = min(len(audio), sample_rate)
    if audio.ndim == 1:
        noise_clip = audio[:noise_samples]
        return nr.reduce_noise(
            y=audio,
            sr=sample_rate,
            y_noise=noise_clip,
            prop_decrease=prop_decrease,
            stationary=stationary,
        )

    denoised_channels = []
    for channel in range(audio.shape[1]):
        channel_data = audio[:, channel]
        noise_clip = channel_data[:noise_samples]
        denoised = nr.reduce_noise(
            y=channel_data,
            sr=sample_rate,
            y_noise=noise_clip,
            prop_decrease=prop_decrease,
            stationary=stationary,
        )
        denoised_channels.append(denoised)
    return np.stack(denoised_channels, axis=1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "State-of-the-art spectral noise reduction for piano recordings. "
            "Input: mp3. Output: wav."
        )
    )
    parser.add_argument("--input", "-i", type=Path, required=True, help="Input MP3")
    parser.add_argument("--output", "-o", type=Path, required=True, help="Output WAV")
    parser.add_argument(
        "--noise-duration",
        type=float,
        default=1.0,
        help="Seconds to sample for noise profile (default: 1.0)",
    )
    parser.add_argument(
        "--prop-decrease",
        type=float,
        default=0.9,
        help="Noise reduction strength between 0 and 1 (default: 0.9)",
    )
    parser.add_argument(
        "--stationary",
        action="store_true",
        help="Use stationary noise estimation",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    audio, sample_rate = load_audio(args.input)
    denoised = reduce_noise(
        audio,
        sample_rate,
        noise_duration=args.noise_duration,
        prop_decrease=args.prop_decrease,
        stationary=args.stationary,
    )
    sf.write(args.output, denoised, sample_rate)


if __name__ == "__main__":
    main()
