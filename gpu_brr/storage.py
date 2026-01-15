import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


DATA_DIR = Path(__file__).parent / "data"


class RecordingStorage:
    def __init__(self, data_dir: Path = DATA_DIR):
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)

    def save_recording(self, name: str, data: List[Dict]) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.json"
        filepath = self.data_dir / filename

        metadata = {
            "name": name,
            "start_time": data[0]["timestamp"] if data else datetime.now().isoformat(),
            "end_time": data[-1]["timestamp"] if data else datetime.now().isoformat(),
            "sample_count": len(data),
            "data": data,
        }

        with open(filepath, "w") as f:
            json.dump(metadata, f, indent=2)

        return str(filepath)

    def load_recording(self, filepath: str) -> Dict:
        with open(filepath, "r") as f:
            return json.load(f)

    def list_recordings(self) -> List[Dict]:
        recordings = []
        for filepath in sorted(self.data_dir.glob("*.json"), reverse=True):
            try:
                with open(filepath, "r") as f:
                    metadata = json.load(f)
                    recordings.append(
                        {
                            "name": metadata.get("name", "Unknown"),
                            "filepath": str(filepath),
                            "start_time": metadata.get("start_time"),
                            "end_time": metadata.get("end_time"),
                            "sample_count": metadata.get("sample_count", 0),
                        }
                    )
            except (json.JSONDecodeError, KeyError):
                continue

        return recordings

    def get_recording_by_name(self, name: str) -> Optional[str]:
        for filepath in self.data_dir.glob(f"{name}_*.json"):
            return str(filepath)
        return None
