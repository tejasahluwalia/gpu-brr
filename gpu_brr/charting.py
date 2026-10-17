from datetime import datetime
from pathlib import Path
from typing import Dict, List

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class ChartGenerator:
    def __init__(self):
        self.output_dir = Path(__file__).parent.parent / "output"
        self.output_dir.mkdir(exist_ok=True)

    def create_chart(self, recording: Dict, output_path: str | None = None) -> str:
        data = recording["data"]
        df = pd.DataFrame(data)

        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")
        df["time_elapsed"] = (
            df["timestamp"] - df["timestamp"].iloc[0]
        ).dt.total_seconds()

        fig = make_subplots(
            rows=3,
            cols=2,
            subplot_titles=[
                "Power Draw (W)",
                "Graphics Clock Speed (MHz)",
                "Memory Clock Speed (MHz)",
                "Temperature (°C)",
                "Fan Speed (%)",
                "P-State",
                "Combined Overview",
            ],
            specs=[
                [{"secondary_y": False}, {"secondary_y": False}],
                [{"secondary_y": False}, {"secondary_y": False}],
                [{"secondary_y": False}, {"secondary_y": True}],
            ],
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["power_draw_watts"],
                name="Power (W)",
                mode="lines+markers",
            ),
            row=1,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["graphics_clock_speed_mhz"],
                name="Graphics Clock (MHz)",
                mode="lines+markers",
            ),
            row=1,
            col=2,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["memory_clock_speed_mhz"],
                name="Memory Clock (MHz)",
                mode="lines+markers",
            ),
            row=1,
            col=2,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["temperature_c"],
                name="Temp (°C)",
                mode="lines+markers",
            ),
            row=2,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["fan_speed_percent"],
                name="Fan (%)",
                mode="lines+markers",
            ),
            row=2,
            col=2,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"], y=df["pstate"], name="P-State", mode="markers"
            ),
            row=3,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["power_draw_watts"],
                name="Power",
                line=dict(color="blue"),
            ),
            row=3,
            col=2,
            secondary_y=False,
        )

        fig.add_trace(
            go.Scatter(
                x=df["time_elapsed"],
                y=df["temperature_c"],
                name="Temp",
                line=dict(color="red"),
            ),
            row=3,
            col=2,
            secondary_y=True,
        )

        fig.update_xaxes(title_text="Time (seconds)", row=3, col=2)
        fig.update_yaxes(title_text="Power (W)", row=3, col=2)
        fig.update_yaxes(title_text="Temp (°C)", row=3, col=2, secondary_y=True)

        name = recording.get("name", "recording")
        start_time = datetime.fromisoformat(recording["start_time"]).strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        fig.update_layout(
            title=f"GPU Monitoring: {name}<br>Started: {start_time}",
            showlegend=False,
            height=900,
        )

        if output_path is None:
            output_path = self.output_dir / f"{name}_chart.html"

        fig.write_html(str(output_path))

        return str(output_path)

    def compare_recordings(
        self, recordings: List[Dict], output_path: str | None = None
    ) -> str:
        fig = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=[
                "Power Draw Comparison (W)",
                "Graphics Clock Speed Comparison (MHz)",
                "Memory Clock Speed Comparison (MHz)",
                "Temperature Comparison (°C)",
                "Fan Speed Comparison (%)",
            ],
        )

        colors = ["blue", "red", "green", "orange", "purple", "brown"]

        for i, recording in enumerate(recordings):
            data = recording["data"]
            df = pd.DataFrame(data)

            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")
            df["time_elapsed"] = (
                df["timestamp"] - df["timestamp"].iloc[0]
            ).dt.total_seconds()

            name = recording.get("name", f"Recording {i + 1}")
            color = colors[i % len(colors)]

            fig.add_trace(
                go.Scatter(
                    x=df["time_elapsed"],
                    y=df["power_draw_watts"],
                    name=f"{name} (W)",
                    mode="lines",
                    line=dict(color=color),
                ),
                row=1,
                col=1,
            )

            fig.add_trace(
                go.Scatter(
                    x=df["time_elapsed"],
                    y=df["graphics_clock_speed_mhz"],
                    name=f"{name} (MHz)",
                    mode="lines",
                    line=dict(color=color),
                    showlegend=False,
                ),
                row=1,
                col=2,
            )

            fig.add_trace(
                go.Scatter(
                    x=df["time_elapsed"],
                    y=df["memory_clock_speed_mhz"],
                    name=f"{name} (MHz)",
                    mode="lines",
                    line=dict(color=color),
                    showlegend=False,
                ),
                row=1,
                col=2,
            )

            fig.add_trace(
                go.Scatter(
                    x=df["time_elapsed"],
                    y=df["temperature_c"],
                    name=f"{name} (°C)",
                    mode="lines",
                    line=dict(color=color),
                    showlegend=False,
                ),
                row=2,
                col=1,
            )

            fig.add_trace(
                go.Scatter(
                    x=df["time_elapsed"],
                    y=df["fan_speed_percent"],
                    name=f"{name} (%)",
                    mode="lines",
                    line=dict(color=color),
                    showlegend=False,
                ),
                row=2,
                col=2,
            )

        fig.update_xaxes(title_text="Time (seconds)")
        fig.update_layout(
            title="GPU Recordings Comparison", height=700, hovermode="x unified"
        )

        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.output_dir / f"comparison_{timestamp}.html"

        fig.write_html(str(output_path))

        return str(output_path)
