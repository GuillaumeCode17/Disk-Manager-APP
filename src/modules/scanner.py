import os
import json
import shutil
from datetime import datetime
from colorama import Fore, Style


def scan_disk_top_level(disk_path, disk_number, output_json=None):

    if output_json is None:
        output_json = f"src/data/disk_{disk_number}_top_level.json"

    index = []

    try:
        # 🔥 GET DISK SPACE INFO
        total, used, free = shutil.disk_usage(disk_path)

        for item in os.listdir(disk_path):
            full_path = os.path.join(disk_path, item)
            try:
                stat = os.stat(full_path)
                index.append(
                    {
                        "type": "folder" if os.path.isdir(full_path) else "file",
                        "path": full_path,
                        "name": item,
                        "size": stat.st_size if os.path.isfile(full_path) else 0,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    }
                )
            except Exception as e:
                print(f"Skipped {full_path}: {e}")

        # 🔥 Wrap with DISK metadata now
        data = {
            "disk_number": disk_number,
            "scan_date": datetime.now().isoformat(),
            "disk_space": {
                "total_bytes": total,
                "used_bytes": used,
                "free_bytes": free,
                "total_gb": round(total / (1024**3), 2),
                "used_gb": round(used / (1024**3), 2),
                "free_gb": round(free / (1024**3), 2),
            },
            "items": index,
        }

        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        print(
            Fore.LIGHTMAGENTA_EX
            + "\nScanning of Top-level scan completed on disk "
            + Fore.LIGHTCYAN_EX
            + f"#{disk_number}."
            + Style.RESET_ALL
        )
        print(
            Fore.LIGHTMAGENTA_EX
            + f"Free space: "
            + Fore.LIGHTCYAN_EX
            + f"{round(free / (1024**3), 2)} GB"
            + Style.RESET_ALL
        )

        return data

    except Exception as e:
        print(f"Failed to scan disk: {e}")
        return None
