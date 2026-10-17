import subprocess
from datetime import datetime
from typing import Dict


def get_gpu_stats() -> Dict[str, float]:
    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=timestamp,power.draw,clocks.current.graphics,temperature.gpu,fan.speed,pstate,clocks.current.memory",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=5,
        )

        if result.returncode != 0:
            raise RuntimeError(f"nvidia-smi failed: {result.stderr}")

        line = result.stdout.strip()
        parts = [p.strip() for p in line.split(",")]

        if len(parts) < 6:
            raise RuntimeError(f"Unexpected nvidia-smi output: {line}")

        timestamp_str = parts[0]
        power_draw = float(parts[1])
        graphics_clock_speed = float(parts[2])
        temperature = float(parts[3])
        fan_speed = float(parts[4])
        pstate_str = parts[5].strip()
        memory_clock_speed = float(parts[6])

        pstate = (
            int(pstate_str.replace("P", "")) if pstate_str.startswith("P") else None
        )

        stats = {
            "timestamp": datetime.now().isoformat(),
            "power_draw_watts": power_draw,
            "graphics_clock_speed_mhz": graphics_clock_speed,
            "memory_clock_speed_mhz": memory_clock_speed,
            "temperature_c": temperature,
            "fan_speed_percent": fan_speed,
            "pstate": pstate,
        }

        return stats

    except subprocess.TimeoutExpired:
        raise RuntimeError("nvidia-smi query timed out")
    except FileNotFoundError:
        raise RuntimeError("nvidia-smi not found. Ensure NVIDIA drivers are installed.")
    except (ValueError, IndexError) as e:
        raise RuntimeError(f"Failed to parse nvidia-smi output: {e}")
