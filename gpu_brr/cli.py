import shutil
import signal
import subprocess
import sys
import time
import webbrowser
from datetime import datetime
from pathlib import Path

import click

from gpu_brr.charting import ChartGenerator
from gpu_brr.collector import get_gpu_stats
from gpu_brr.storage import RecordingStorage

storage = RecordingStorage()
chart_gen = ChartGenerator()


@click.group()
def cli():
    pass


@cli.command()
@click.option("--name", "-n", required=True, help="Name for the recording session")
@click.option(
    "--interval", "-i", default=1.0, help="Sampling interval in seconds (default: 1.0)"
)
@click.option(
    "--duration",
    "-d",
    type=float,
    help="Maximum recording duration in seconds (optional)",
)
def monitor(name: str, interval: float, duration: float | None):
    if duration is not None:
        click.echo(
            f"Starting GPU monitoring for '{name}' with {interval}s interval for {duration}s (approximate)..."
        )
    else:
        click.echo(f"Starting GPU monitoring for '{name}' with {interval}s interval...")
    click.echo("Press Ctrl+C to stop recording and save")

    data = []
    recording_active = [True]
    start_time = time.time()

    def signal_handler(sig, frame):
        recording_active[0] = False
        click.echo("\nStopping recording...")

    signal.signal(signal.SIGINT, signal_handler)

    try:
        while recording_active[0]:
            if duration is not None and (time.time() - start_time) >= duration:
                click.echo(f"\nDuration limit reached ({duration}s)")
                recording_active[0] = False
                break

            try:
                stats = get_gpu_stats()
                data.append(stats)
                click.echo(
                    f"[{stats['timestamp']}] Power: {stats['power_draw_watts']:.1f}W | "
                    f"Clock: {stats['clock_speed_mhz']:.0f}MHz | "
                    f"Temp: {stats['temperature_c']:.1f}°C | "
                    f"Fan: {stats['fan_speed_percent']:.0f}% | "
                    f"P-State: P{stats['pstate']}"
                )
            except RuntimeError as e:
                click.echo(f"Error collecting stats: {e}", err=True)

            time.sleep(interval)

    except KeyboardInterrupt:
        pass

    if data:
        filepath = storage.save_recording(name, data)
        click.echo(f"Recording saved to: {filepath}")
        click.echo(f"Total samples: {len(data)}")
        click.echo(f"Duration: {time.time() - start_time:.1f}s")
    else:
        click.echo("No data collected")


@cli.command()
@click.option("--name", "-n", required=True, help="Name of the recording to review")
@click.option(
    "--output", "-o", help="Output file path (default: output/<name>_chart.html)"
)
def review(name: str, output: str):
    filepath = storage.get_recording_by_name(name)

    if not filepath:
        click.echo(f"No recording found with name '{name}'", err=True)
        sys.exit(1)

    recording = storage.load_recording(filepath)
    output_path = chart_gen.create_chart(recording, output)

    click.echo(f"Chart saved to: {output_path}")
    click.echo(f"Open in browser: file://{Path(output_path).absolute()}")


@cli.command()
def list():
    recordings = storage.list_recordings()

    if not recordings:
        click.echo("No recordings found")
        return

    click.echo("Available recordings:")
    click.echo("-" * 80)

    for rec in recordings:
        start = rec["start_time"].replace("T", " ") if rec["start_time"] else "Unknown"
        end = rec["end_time"].replace("T", " ") if rec["end_time"] else "Unknown"

        click.echo(f"Name: {rec['name']}")
        click.echo(f"  File: {Path(rec['filepath']).name}")
        click.echo(f"  Start: {start}")
        click.echo(f"  End: {end}")
        click.echo(f"  Samples: {rec['sample_count']}")
        click.echo()


@cli.command()
@click.option(
    "--names", "-n", multiple=True, required=True, help="Names of recordings to compare"
)
@click.option(
    "--output",
    "-o",
    help="Output file path (default: output/comparison_<timestamp>.html)",
)
def compare(names: tuple, output: str):
    if len(names) < 2:
        click.echo("At least 2 recordings required for comparison", err=True)
        sys.exit(1)

    recordings = []
    for name in names:
        filepath = storage.get_recording_by_name(name)
        if not filepath:
            click.echo(f"No recording found with name '{name}'", err=True)
            sys.exit(1)
        recordings.append(storage.load_recording(filepath))

    output_path = chart_gen.compare_recordings(recordings, output)

    click.echo(f"Comparison chart saved to: {output_path}")
    click.echo(f"Open in browser: file://{Path(output_path).absolute()}")


@cli.command()
@click.option(
    "--duration", "-d", required=True, type=float, help="Benchmark duration in seconds"
)
@click.option("--width", type=int, required=True, help="Custom width in pixels")
@click.option("--height", type=int, required=True, help="Custom height in pixels")
@click.option(
    "--name", "-n", help="Recording session name (default: furmark_<timestamp>)"
)
@click.option("--interval", "-i", default=1.0, help="Sampling interval in seconds")
@click.option(
    "--open-browser/--no-open-browser",
    default=True,
    help="Open chart in browser after completion",
)
@click.option("--fullscreen", is_flag=True, help="Run in fullscreen")
def furmark(duration, preset, width, height, name, interval, open_browser, fullscreen):
    if name is None:
        name = f"furmark_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    click.echo(f"Starting FurMark benchmark for {duration}s with monitoring...")
    click.echo(f"Recording name: {name}")

    furmark_cmd = [
        "furmark",
        "--demo",
        "furmark-gl",
        "--benchmark",
        "--duration-ms",
        str(int(duration * 1000)),
    ]
    if preset:
        furmark_cmd.append(f"--{preset}")
    else:
        furmark_cmd.extend(["--width", str(width), "--height", str(height)])
    if fullscreen:
        furmark_cmd.append("--fullscreen")
    furmark_cmd.append("--no-score-box")
    furmark_cmd.append("--disable-logfile")

    if not shutil.which("furmark"):
        raise click.UsageError(
            "FurMark executable not found in PATH. Please install FurMark."
        )

    click.echo(f"Running: {' '.join(furmark_cmd)}")

    data = []
    recording_active = [True]
    start_time = time.time()

    def signal_handler(sig, frame):
        recording_active[0] = False
        click.echo("\nInterrupt received, stopping...")

    signal.signal(signal.SIGINT, signal_handler)

    proc = None
    try:
        proc = subprocess.Popen(
            furmark_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True
        )
        click.echo(f"FurMark started (PID: {proc.pid})")

        while recording_active[0] and proc.poll() is None:
            if duration is not None and (time.time() - start_time) >= duration + 5:
                click.echo("Duration exceeded, terminating FurMark...")
                proc.terminate()
                break

            try:
                stats = get_gpu_stats()
                data.append(stats)
                click.echo(
                    f"[{stats['timestamp']}] Power: {stats['power_draw_watts']:.1f}W | "
                    f"Clock: {stats['clock_speed_mhz']:.0f}MHz | "
                    f"Temp: {stats['temperature_c']:.1f}°C | "
                    f"Fan: {stats['fan_speed_percent']:.0f}% | "
                    f"P-State: P{stats['pstate']}"
                )
            except RuntimeError as e:
                click.echo(f"Error collecting stats: {e}", err=True)

            time.sleep(interval)

        if proc.poll() is not None:
            stdout, stderr = proc.communicate()
            if proc.returncode != 0:
                click.echo(
                    f"FurMark exited with error code {proc.returncode}", err=True
                )
                if stderr:
                    click.echo(f"FurMark stderr: {stderr}", err=True)
        elif proc.poll() is None:
            click.echo("FurMark still running, terminating...")
            proc.terminate()
            stdout, stderr = proc.communicate(timeout=5)

    except KeyboardInterrupt:
        click.echo("\nInterrupted by user")
        if proc is not None and proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)
    except Exception as e:
        click.echo(f"Error during benchmark: {e}", err=True)
        if proc is not None and proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)
        raise

    if data:
        filepath = storage.save_recording(name, data)
        click.echo(f"Recording saved to: {filepath}")
        click.echo(f"Total samples: {len(data)}")
        click.echo(f"Duration: {time.time() - start_time:.1f}s")

        output_path = chart_gen.create_chart(storage.load_recording(filepath))
        click.echo(f"Chart saved to: {output_path}")
        click.echo(f"Open in browser: file://{Path(output_path).absolute()}")
        if open_browser:
            webbrowser.open(f"file://{Path(output_path).absolute()}")
    else:
        click.echo("No data collected")


def main():
    cli()


if __name__ == "__main__":
    main()
