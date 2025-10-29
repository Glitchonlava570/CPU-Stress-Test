# Safe CPU Stress Test

This repository contains a **safe** Python CPU stress-test script that:
- runs CPU-bound workers for a limited duration,
- monitors CPU usage and (if available) temperature sensors via `psutil`,
- stops automatically if a temperature threshold is reached,
- and exits cleanly on Ctrl+C.

**IMPORTANT:** Do **not** use this to intentionally damage hardware. Run only on test machines, VMs, or spare devices and monitor temperatures/power.

## Quick start

1. Create a Python virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run the script (defaults: 30s, 85°C shutdown threshold):
   ```bash
   python stress_test.py
   ```

3. To change defaults, edit the constants at the bottom of `stress_test.py` or run it with arguments (you can modify the script to accept CLI args).

## Files in this repo

- `stress_test.py` — the safe stress-test script.
- `requirements.txt` — Python dependencies (`psutil`).
- `README.md` — this file.
- `CONTRIBUTING.md` — contribution notes.
- `LICENSE` — MIT License.
- `.gitignore` — ignores typical Python artifacts.

