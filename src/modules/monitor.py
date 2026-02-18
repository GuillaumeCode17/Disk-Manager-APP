import os
import re
import time
import threading

from src.modules.scanner import scan_disk_top_level
from colorama import Fore, Style


def scan_current_disk(disk_path):
    pattern = re.compile(r"agent_disk_(\d+)\.json")
    for item in os.listdir(disk_path):
        match = pattern.match(item)
        if match:
            return int(match.group(1))
    return None


def monitor_drive(drive_letter="E:\\", interval=2):

    def watcher():
        last_state = None
        while True:
            current_state = os.path.exists(drive_letter)

            if current_state != last_state:
                if current_state:
                    print(
                        Fore.LIGHTCYAN_EX
                        + "\n       [+] "
                        + "Drive "
                        + Fore.LIGHTGREEN_EX
                        + f"{drive_letter} "
                        + Fore.LIGHTCYAN_EX
                        + "CONNECTED\n"
                        + Style.RESET_ALL
                    )
                    driver_number = scan_current_disk(drive_letter)
                    if driver_number is None:
                        print(
                            Fore.LIGHTRED_EX
                            + "No Flag Agent detected, please create one."
                            + Style.RESET_ALL
                        )
                        return
                    else:
                        scan_disk_top_level(drive_letter, driver_number)
                else:
                    print(
                        Fore.LIGHTRED_EX
                        + "\n\n       [+] "
                        + "Drive "
                        + Fore.LIGHTGREEN_EX
                        + f"{drive_letter} "
                        + Fore.LIGHTRED_EX
                        + "DISCONNECTED\n"
                        + Style.RESET_ALL
                    )

                last_state = current_state

            time.sleep(interval)

    t = threading.Thread(target=watcher, daemon=True)
    t.start()
