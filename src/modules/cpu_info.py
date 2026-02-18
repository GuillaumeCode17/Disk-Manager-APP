# cpu_info_windows.py
import psutil
import cpuinfo
import platform

def get_windows_cpu_temp():
    """
    Returns a list of CPU core temperatures on Windows using WMI.
    Requires 'wmi' module.
    """
    temps = []
    try:
        import wmi
        w = wmi.WMI(namespace="root\\wmi")
        for sensor in w.MSAcpi_ThermalZoneTemperature():
            # Temperature is in tenths of Kelvin
            current_c = (sensor.CurrentTemperature / 10.0) - 273.15
            temps.append({
                'sensor': sensor.InstanceName,
                'current': round(current_c, 1)
            })
    except ImportError:
        temps.append({'error': 'wmi module not installed'})
    except Exception as e:
        temps.append({'error': str(e)})
    return temps

def get_cpu_info():
    info = {}
    
    # Basic CPU info
    cpu = cpuinfo.get_cpu_info()
    info['brand'] = cpu.get('brand_raw', 'Unknown')
    info['arch'] = cpu.get('arch', 'Unknown')
    info['bits'] = cpu.get('bits', 'Unknown')
    info['count_physical'] = psutil.cpu_count(logical=False)
    info['count_logical'] = psutil.cpu_count(logical=True)
    
    # CPU frequency
    freq = psutil.cpu_freq()
    if freq:
        info['frequency'] = {
            'current_mhz': freq.current,
            'min_mhz': freq.min,
            'max_mhz': freq.max
        }
    
    # CPU usage per core
    info['usage_percent'] = psutil.cpu_percent(interval=1, percpu=True)
    
    # CPU temperatures (Windows 11 safe)
    # if platform.system() == "Windows":
    #     info['temperatures'] = get_windows_cpu_temp()
    # else:
    #     # Linux/BSD fallback
    #     cpu_temps = []
    #     if hasattr(psutil, "sensors_temperatures"):
    #         temps = psutil.sensors_temperatures()
    #         if temps:
    #             for name, entries in temps.items():
    #                 for entry in entries:
    #                     cpu_temps.append({
    #                         'sensor': name,
    #                         'label': entry.label,
    #                         'current': entry.current,
    #                         'high': entry.high,
    #                         'critical': entry.critical
    #                     })
    #     info['temperatures'] = cpu_temps
    
    return info

# Standalone test
if __name__ == "__main__":
    from pprint import pprint
    pprint(get_cpu_info())
