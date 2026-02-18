import subprocess, json, time, re, os, colorama, threading, sys, itertools, glob

from pathlib import Path
from datetime import datetime
from colorama import init, Fore, Style

from src.modules.scanner import scan_disk_top_level
from src.modules.monitor import monitor_drive
from src.modules.cpu_info import get_cpu_info

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "src", "data")

error_ascii = r"""
 (╯°□°）╯︵ ┻━┻
"""

_loading = False

"""Spinning Animation"""
def spinner_animation(message="   Collecting CPU Data"):
    spinner = itertools.cycle(["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"])

    while _loading:
        sys.stdout.write(
            Fore.LIGHTCYAN_EX
            + f"\r{message} "
            + Fore.YELLOW
            + next(spinner)
            + Style.RESET_ALL
        )
        sys.stdout.flush()
        time.sleep(0.1)


def print_cpu_ascii(cpu_data):
    print(Fore.CYAN + "╔" + "═" * 60 + "╗")
    print(
        Fore.CYAN
        + "║"
        + Style.BRIGHT
        + "🖥 CPU INFORMATION".center(60)
        + Fore.CYAN
        + "║"
    )
    print(Fore.CYAN + "╠" + "═" * 60 + "╣")

    # Basic Info
    print(Fore.YELLOW + f"Brand: {Style.BRIGHT}{cpu_data.get('brand','N/A')}")
    print(
        Fore.YELLOW
        + f"Architecture: {Style.BRIGHT}{cpu_data.get('arch','N/A')} ({cpu_data.get('bits','N/A')} bits)"
    )
    print(
        Fore.YELLOW
        + f"Cores: {Style.BRIGHT}{cpu_data.get('count_physical','N/A')} physical / {cpu_data.get('count_logical','N/A')} logical"
    )

    print(Fore.CYAN + "─" * 60)

    # Frequency
    freq = cpu_data.get("frequency", {})
    print(
        Fore.GREEN
        + f"Frequency (MHz): Current {freq.get('current_mhz','N/A')}, Min {freq.get('min_mhz','N/A')}, Max {freq.get('max_mhz','N/A')}"
    )

    print(Fore.CYAN + "─" * 60)

    # Usage per core
    usage = cpu_data.get("usage_percent", [])
    if usage:
        print(Fore.MAGENTA + "CPU Usage per Core:")
        for i, u in enumerate(usage):
            bar_len = int(u // 2)  # 50% scale for bar
            bar = Fore.RED + "█" * bar_len + Fore.WHITE + "░" * (43 - bar_len)
            print(f" Core {i}: {u:5.1f}% |{bar}|")

    # Temperatures
    # temps = cpu_data.get('temperatures', [])
    # if temps:
    #     print(Fore.BLUE + "Temperatures:")
    #     for t in temps:
    #         if 'error' in t:
    #             print(Fore.RED + f"  ❌ {t['error']}")
    #         else:
    #             sensor = t.get('sensor','Unknown')
    #             temp = t.get('current','N/A')
    #             print(Fore.BLUE + f"  🌡 {sensor}: {temp}°C")
    # else:
    #     print(Fore.BLUE + "Temperatures: N/A")
    print(Fore.CYAN + "╚" + "═" * 60 + "╝")


"""Creation of json agent disk file for tracking disk"""


def create_empty_json(drive_letter, file_name):
    file_path = f"{drive_letter}:\\{file_name}"
    data = {
        "secret_ascii": [
            "                                .----.",
            "                             _.'__    `.",
            "                        .--(#)(##)---/#\\",
            "                      .' @          /###\\",
            "                      :         ,   #####",
            "                       `-..__.-' _.-\\###/",
            "                             `;_:    `\"'",
            '                           .\'"""""""`.',
            "                          /,  .-.  ,\\",
            "                         ||  (   )  ||",
            "                          \\   `-'   /",
            "                           `-.___.-'",
            "                      I see you're tring to check some data",
            "                      The data are in Disk Top Level json in src/data folder.",
            "                      Have fun, anon.",
        ]
    }
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        print(f"[+] Secret JSON created at: {file_path}")
        return True

    except Exception as e:
        print(f"[!] Error creating JSON: {e}")
        return False


"""Function to print the current disk space left"""


def disk_space_bar(disk_number, json_path=None, bar_length=20):

    if json_path is None:
        json_path = f"src/data/disk_{disk_number}_top_level.json"

    with open(json_path, "r") as f:
        data = json.load(f)

    disk_num = data["disk_number"]
    total = data["disk_space"]["total_bytes"]
    free = data["disk_space"]["free_bytes"]
    # free_gb = data["disk_space"]["free_gb"]

    total_gb = total / (1024**3)
    free_gb = free / (1024**3)

    used = total - free
    used_gb = used / (1024**3)
    used_ratio = used / total

    filled = int(bar_length * used_ratio)
    empty = bar_length - filled

    bar = "█" * filled + "░" * empty

    # Dynamic color based on free %
    free_ratio = free / total

    if free_ratio > 0.50:
        color = Fore.GREEN
    elif free_ratio > 0.20:
        color = Fore.YELLOW
    else:
        color = Fore.RED

    print(
        f"""\n
    {color}Disk {disk_num}  [{bar}]  {used_gb:.0f}/{total_gb:.0f} GB
    {Style.RESET_ALL}\n
"""
    )


"""Function to print the content of the disk number selected"""


def print_disk_content(disk_number):
    try:
        database_file = os.path.join(DATA_DIR, f"disk_{disk_number}_top_level.json")
        if database_file == "":
            print(
                Fore.LIGHTRED_EX
                + f"No database found under disk #{disk_number}"
                + Style.RESET_ALL
            )
        with open(database_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"\n=== Content of Disk {disk_number} ===\n")
        print(
            Fore.LIGHTYELLOW_EX
            + f"All Files, Folders, of the Top Level of Disk "
            + Fore.LIGHTGREEN_EX
            + f"#{disk_number}"
            + Fore.LIGHTYELLOW_EX
            + ":\n"
            + Style.RESET_ALL
        )
        for item in data["items"]:
            # print(f"This is the {item}")
            print(Fore.LIGHTCYAN_EX + f" --   {item["name"]}" + Style.RESET_ALL)
    except Exception as e:
        print(e)
        print("...")
        print(
            Fore.LIGHTRED_EX
            + f"--- Database "
            + Fore.LIGHTGREEN_EX
            + f"#{disk_number} "
            + Fore.LIGHTRED_EX
            + "not found. "
            + Style.RESET_ALL
        )


"""Function to check the current disk number connected"""


def check_disk_number(disk_path):
    pattern = re.compile(r"agent_disk_(\d+)\.json")
    for item in os.listdir(disk_path):
        match = pattern.match(item)
        if match:
            return int(match.group(1))
    return None


def search_disks_json(json_folder, keyword):
    matches = []
    # Find all JSON files in the folder
    json_files = glob.glob(os.path.join(json_folder, "*.json"))

    for json_file in json_files:
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            print(f"Failed to read {json_file}: {e}")
            continue

        disk_number = data.get("disk_number", "Unknown")
        for item in data.get("items", []):
            if keyword.lower() in item["name"].lower():
                match_info = {
                    "disk_number": disk_number,
                    "type": item["type"],
                    "name": item["name"],
                    "path": item["path"],
                }
                matches.append(match_info)

    return matches


def main():
    global error_ascii
    global _loading
    init(autoreset=True)
    monitor_drive("E:\\")
    print(
        Fore.CYAN
        + Style.BRIGHT
        + r"""
                             ______
                          .-'      `-.
                         /            \
                        |,  .-.  .-.  ,|
                        | )(_o/  \o_)( |
                        |/     /\     \|
                        (_     ^^     _)
                         \__|IIIIII|__/
                          | \IIIIII/ |
                          \          /
                           `--------`
        ╔══════════════════════════════════════════════╗
        ║           WELCOME TO DISK MANAGER            ║
        ╚══════════════════════════════════════════════╝
"""
        + Style.RESET_ALL
    )
    time.sleep(1)
    # current_number = scan_current_disk(r"E:/")
    # if current_number == None:
    #     print(
    #         Fore.LIGHTRED_EX
    #         + "\nNo Flag Agent detected, please create one."
    #         + Style.RESET_ALL
    #     )

    json_folder = "src/data"  # Folder containing all disk_*.json
    while True:
        keyword = input(
            Fore.LIGHTGREEN_EX
            + "\nEnter your keyword, Disk number or push "
            + Fore.LIGHTYELLOW_EX
            + "(m) "
            + Fore.LIGHTGREEN_EX
            + "for the menu: "
            + Style.RESET_ALL
        )
        if keyword.lower() == "e":
            print("\n")
            break

        elif keyword.lower() == "":
            continue

        elif keyword.lower() == "m":
            print(
                f"""{Fore.MAGENTA}
        ╔══════════════════════════════════════════════╗
        ║            ⚡ COMMAND CONSOLE ⚡             ║
        ╠══════════════════════════════════════════════╣
        {Fore.CYAN}║  [S]  Scan Disk                              ║
        ║  [C]  Create a disk agent                    ║
        ║  [M]  Show Menu                              ║
        ║  [I]  System Info                            ║
        ║  [A]  Show All Disks                         ║
        {Fore.RED}║  [E]  Exit                                   ║
        ╚══════════════════════════════════════════════╝
            {Style.RESET_ALL}"""
            )
            continue
        elif keyword.lower() == "i":
            _loading = True
            # Start animation in background thread
            t = threading.Thread(target=spinner_animation)
            t.start()
            # Collect CPU info (this blocks)
            cpu_data = get_cpu_info()

            # Stop animation
            _loading = False
            t.join()
            sys.stdout.write("\r" + " " * 50 + "\r")  # clear line
            print_cpu_ascii(cpu_data)

        elif keyword.lower() == "c":
            disk_number = input(
                Fore.LIGHTCYAN_EX
                + "Please enter the number of the disk: "
                + Style.RESET_ALL
            )
            if os.path.exists("E://"):
                create_empty_json("E", f"agent_disk_{disk_number}.json")
                ascii_art = rf'''
                .----.
            _.'__    `.
        .--(#)(##)---/#\
        .' @          /###\
        :         ,   #####
        `-..__.-' _.-\###/
                `;_:    `"' 
            .'"""""`.
            /,  .-.  ,\
            ||  (   )  ||
            \   `-'   /
            `-.___.-'
            
        Agent Disk #{disk_number} Created !
        '''
                print(Fore.BLUE + Style.BRIGHT + ascii_art + Style.RESET_ALL)
                continue
            else:
                print(
                    Fore.LIGHTRED_EX
                    + error_ascii
                    + "\nPlease connect the disk before trying to create an agent disk..."
                    + Style.RESET_ALL
                )
                continue

        elif keyword.lower() == "s":
            try:
                current_number = check_disk_number("E://")
                if current_number != None:
                    scan_disk_top_level("E://", current_number)
                else:
                    print(
                        Fore.LIGHTRED_EX
                        + error_ascii
                        + "\nPlease create an agent disk before trying to scan...( Look in the menu )"
                        + Style.RESET_ALL
                    )
            except Exception as e:
                print(
                    Fore.LIGHTRED_EX
                    + error_ascii
                    + "\nPlease create an agent disk before trying to scan...( Look in the menu )"
                    + Style.RESET_ALL
                )
            continue

        if os.path.exists("E://"):
            try:
                current_number = check_disk_number("E://")
            except Exception as e:
                print(
                    Fore.LIGHTRED_EX
                    + "\nPlease connect the disk before trying to scan it.."
                    + Style.RESET_ALL
                )
            if current_number == None:
                print(
                    Fore.LIGHTRED_EX
                    + "No Flag Agent detected, please create one."
                    + Style.RESET_ALL
                )
        else:
            print(
                Fore.LIGHTRED_EX
                + "\nNo Auto Scan, Disk Disconnected.\n"
                + Style.RESET_ALL
            )

        if keyword.isalpha() and len(keyword) <= 2:
            print(
                Fore.LIGHTRED_EX
                + "Error, Keyword search must be at least 3 letters."
                + Style.RESET_ALL
            )
            continue
        if keyword.lower().isdigit():
            disk = int(keyword)
            try:
                print_disk_content(disk)
                disk_space_bar(disk)
            except Exception as e:
                continue
        else:
            results = search_disks_json(json_folder, keyword)
            if results:
                for r in results:
                    if r["name"] != "System Volume Information":
                        print(
                            Fore.LIGHTCYAN_EX
                            + f"- [Disk {r['disk_number']}] [{r['type']}] {r['name']} -> {r['path']}"
                            + Style.RESET_ALL
                        )
                        print("---")
            else:
                print("No matches found.")


if __name__ == "__main__":
    main()
