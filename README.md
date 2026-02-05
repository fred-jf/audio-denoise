# Audio Denoise

Noise floor reduction for piano recordings captured on older phones. The workflow
takes an MP3 input and outputs a cleaned WAV file.

## Requirements

- Python 3.9+
- `ffmpeg` on your PATH (required for decoding MP3 via `pydub`)

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python denoise.py --input input.mp3 --output output.wav
```

### Optional tuning

```bash
python denoise.py \
  --input input.mp3 \
  --output output.wav \
  --noise-duration 1.5 \
  --prop-decrease 0.85 \
  --stationary
```

- `--noise-duration`: seconds sampled from the start for noise profiling.
- `--prop-decrease`: strength of noise attenuation (0-1).
- `--stationary`: improves results for constant noise floors.
