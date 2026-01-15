> [!CAUTION]
> The majority of this code is AI generated and untested. This is a simple tool that I use myself, and have made public for educational purposes.

# GPU Monitor

A CLI utility for monitoring and reviewing NVIDIA GPU performance during overclocking/undervolting benchmarks.

## Features

- Real-time GPU monitoring (power draw, clock speed, temperature, fan speed, P-state)
- Named recording sessions with automatic saving
- Interactive HTML chart visualization
- Comparison of multiple recording sessions
- Uses `nvidia-smi` with accurate `-q -d` flags for data collection

## Installation

```bash
cd gpu_brr.cli
uv sync
```

## Usage

### Start Monitoring

Begin recording GPU metrics with a custom name:

```bash
uv run gpu_brr.cli start --name <session-name>
```

Options:
- `--name, -n`: Name for the recording session (required)
- `--interval, -i`: Sampling interval in seconds (default: 1.0)
- `--duration, -d`: Maximum recording duration in seconds (optional, approximate - may be up to one interval longer)

Example:
```bash
# Manual stop with Ctrl+C
uv run gpu_brr.cli start --name default_clock

# Automatic stop after 60 seconds
uv run gpu_brr.cli start --name stress_test --duration 60 --interval 0.5
```

The utility will display real-time metrics. Run your stress test (FurMark, Unigine Heaven, etc.), then press `Ctrl+C` to stop and save, or let it automatically stop after the specified duration.

### List Recordings

View all saved recording sessions:

```bash
uv run gpu_brr.cli list
```

### Review Recording

Generate an interactive chart for a specific recording:

```bash
uv run gpu_brr.cli review --name <session-name>
```

Options:
- `--name, -n`: Name of the recording to review (required)
- `--output, -o`: Custom output file path (optional)

The chart will be saved as an HTML file. Open it in your browser to interact with the data.

### Compare Recordings

Compare multiple recording sessions side-by-side:

```bash
uv run gpu_brr.cli compare --names <session1> --names <session2> [--names <session3>]
```

Options:
- `--names, -n`: Names of recordings to compare (at least 2 required)
- `--output, -o`: Custom output file path (optional)

Example:
```bash
uv run gpu_brr.cli compare -n default_clock -n overclocked -n undervolted
```

### FurMark Benchmark

Run a FurMark stress test with automatic GPU monitoring and chart generation:

```bash
uv run gpu_brr.cli furmark --duration <seconds> --preset <preset> [options]
```

Options:
- `--duration, -d`: Benchmark duration in seconds (required)
- `--width`: Custom width in pixels (requires --height)
- `--height`: Custom height in pixels (requires --width)
- `--name, -n`: Recording session name (default: furmark_<timestamp>)
- `--interval, -i`: Sampling interval in seconds (default: 1.0)
- `--open-browser/--no-open-browser`: Open chart in browser after completion (default: open)
- `--fullscreen`: Run FurMark in fullscreen mode

Either `--preset` or both `--width` and `--height` must be specified.

Example:
```bash
uv run gpu_brr.cli furmark -d 60 --width 1920 --height 1080 --name furmark_baseline
```

The command will start FurMark with the specified benchmark duration, simultaneously monitor GPU metrics, save the recording, generate an interactive chart, and open it in your browser.

## Workflow Example
1. **Baseline recording (60-second stress test):**
   ```bash
   uv run gpu_brr.cli start --name baseline --duration 60 --interval 0.5
   # Run stress test for exactly 60 seconds
   ```

2. **Overclocked recording (same duration for consistency):**
   ```bash
   # Apply overclock settings
   uv run gpu_brr.cli start --name overclocked --duration 60 --interval 0.5
   # Run same stress test for 60 seconds
   ```

3. **Undervolted recording:**
   ```bash
   # Apply undervolt settings
   uv run gpu_brr.cli start --name undervolted --duration 60 --interval 0.5
   ```

4. **Compare results:**
   ```bash
   uv run gpu_brr.cli compare -n baseline -n overclocked -n undervolted
   ```

## Data Storage

Recordings are saved as JSON files in `gpu_brr/data/` with the format:
`<name>_<timestamp>.json`

Charts are saved in the `output/` directory.

## Requirements

- NVIDIA GPU with drivers installed
- `nvidia-smi` command available
- Python 3.14+
- uv package manager
- FurMark installed (for the `furmark` command)

## Metrics Collected

- **Power Draw** (Watts): Real-time power consumption
- **Clock Speed** (MHz): Graphics clock frequency
- **Temperature** (°C): GPU core temperature
- **Fan Speed** (%): Current fan speed percentage
- **P-State**: Performance state (P0-P12)
