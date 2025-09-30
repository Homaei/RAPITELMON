#!/usr/bin/env python3
"""
Quick fix to add basic working methods to all monitoring classes
"""

import os

# Basic system status method for SystemMonitor
system_status_method = '''
    @safe_execute
    async def get_full_status(self) -> str:
        """Get full system status report"""
        try:
            import psutil
            import socket
            import platform
            from datetime import datetime
            import subprocess
            import os

            # Get basic system info
            hostname = socket.gethostname()
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Get IP address
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(("8.8.8.8", 80))
                ip_addr = s.getsockname()[0]
                s.close()
            except:
                ip_addr = "Unknown"

            # Get uptime
            try:
                uptime_seconds = time.time() - psutil.boot_time()
                uptime_hours = int(uptime_seconds // 3600)
                uptime_minutes = int((uptime_seconds % 3600) // 60)
                uptime_str = f"{uptime_hours}h {uptime_minutes}m"
            except:
                uptime_str = "Unknown"

            # Get CPU temp
            try:
                with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                    temp = float(f.read().strip()) / 1000
                    temp_str = f"{temp:.2f}°C"
            except:
                temp_str = "Unknown"

            # Get system stats
            try:
                cpu_usage = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('/')

                cpu_status = "🟢" if cpu_usage < 70 else "🟡" if cpu_usage < 85 else "🔴"
                mem_status = "🟢" if memory.percent < 70 else "🟡" if memory.percent < 85 else "🔴"
                disk_status = "🟢" if disk.percent < 70 else "🟡" if disk.percent < 85 else "🔴"
            except:
                cpu_usage = 0
                memory = type('obj', (object,), {'percent': 0})
                disk = type('obj', (object,), {'percent': 0})
                cpu_status = mem_status = disk_status = "⚪"

            # Get load average
            try:
                load1, load5, load15 = os.getloadavg()
                load_str = f"1m: {load1:.2f}, 5m: {load5:.2f}, 15m: {load15:.2f}"
            except:
                load_str = "Unknown"

            # Get process count
            try:
                process_count = len(psutil.pids())
            except:
                process_count = "Unknown"

            report = f'''🖥️ {hostname} Status:

🕒 Time: {now}
🌐 IP Address: {ip_addr}
⏳ Uptime: {uptime_str}
🔥 CPU Temperature: {temp_str}
💾 Disk Usage: {disk.percent:.0f}% {disk_status}
📈 Memory Usage: {memory.percent:.2f}% {mem_status}
⚙️ CPU Usage: {cpu_usage:.2f}% {cpu_status}
🖥️ Active Processes: {process_count}
📊 System Load: {load_str}

📊 Advanced Raspberry Pi Monitoring System'''

            return report

        except Exception as e:
            self.logger.error(f"Error getting system status: {e}")
            return f"❌ Error getting system status: {e}"
'''

# Basic CPU report
cpu_report_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed CPU report"""
        try:
            import psutil
            import os
            from datetime import datetime

            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Get CPU info
            cpu_count = psutil.cpu_count()
            cpu_usage = psutil.cpu_percent(interval=1, percpu=True)
            cpu_freq = psutil.cpu_freq()

            # Get load average
            try:
                load1, load5, load15 = os.getloadavg()
            except:
                load1 = load5 = load15 = 0

            # Get temperature
            try:
                with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                    temp = float(f.read().strip()) / 1000
            except:
                temp = 0

            report = f'''⚙️ CPU MONITORING REPORT
{"="*50}
📅 Generated: {now}

🔧 CPU INFORMATION
{"-"*30}
💾 Physical Cores: {psutil.cpu_count(logical=False)}
🧠 Logical Cores: {cpu_count}

📊 CPU USAGE
{"-"*30}
🟢 Overall Usage: {sum(cpu_usage)/len(cpu_usage):.1f}%
🔢 Per-CPU Usage: {", ".join([f"CPU{i}: {u:.1f}%" for i, u in enumerate(cpu_usage)])}

⚖️ LOAD AVERAGE
{"-"*30}
1min:  {load1:.2f}
5min:  {load5:.2f}
15min: {load15:.2f}

🌡️ TEMPERATURE
{"-"*30}
🔥 CPU Temperature: {temp:.1f}°C

{"="*50}
📊 Advanced Raspberry Pi Monitoring System'''

            return report

        except Exception as e:
            self.logger.error(f"Error getting CPU report: {e}")
            return f"❌ Error getting CPU information: {e}"
'''

# Basic Memory report
memory_report_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed memory report"""
        try:
            import psutil
            from datetime import datetime

            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Get memory info
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()

            def format_bytes(bytes_val):
                for unit in ['B', 'KB', 'MB', 'GB']:
                    if bytes_val < 1024:
                        return f"{bytes_val:.1f} {unit}"
                    bytes_val /= 1024
                return f"{bytes_val:.1f} TB"

            report = f'''📈 MEMORY MONITORING REPORT
{"="*50}
📅 Generated: {now}

💾 MEMORY USAGE
{"-"*30}
📊 Total: {format_bytes(memory.total)}
📈 Used: {format_bytes(memory.used)} ({memory.percent:.1f}%)
📉 Available: {format_bytes(memory.available)}
🔄 Cached: {format_bytes(memory.cached)}
📋 Buffers: {format_bytes(memory.buffers)}

💿 SWAP USAGE
{"-"*30}
📊 Total: {format_bytes(swap.total)}
📈 Used: {format_bytes(swap.used)} ({swap.percent:.1f}%)
📉 Free: {format_bytes(swap.free)}

{"="*50}
📊 Advanced Raspberry Pi Monitoring System'''

            return report

        except Exception as e:
            self.logger.error(f"Error getting memory report: {e}")
            return f"❌ Error getting memory information: {e}"
'''

# Basic Disk report
disk_report_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed disk report"""
        try:
            import psutil
            from datetime import datetime

            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            def format_bytes(bytes_val):
                for unit in ['B', 'KB', 'MB', 'GB']:
                    if bytes_val < 1024:
                        return f"{bytes_val:.1f} {unit}"
                    bytes_val /= 1024
                return f"{bytes_val:.1f} TB"

            report_lines = [
                "💾 DISK MONITORING REPORT",
                "="*50,
                f"📅 Generated: {now}",
                "",
                "💿 DISK USAGE",
                "-"*30,
            ]

            # Get disk partitions
            for partition in psutil.disk_partitions():
                try:
                    partition_usage = psutil.disk_usage(partition.mountpoint)

                    status = "🟢"
                    if partition_usage.percent > 85:
                        status = "🔴"
                    elif partition_usage.percent > 70:
                        status = "🟡"

                    report_lines.extend([
                        f"📁 {partition.device} ({partition.mountpoint})",
                        f"   📊 Total: {format_bytes(partition_usage.total)}",
                        f"   📈 Used: {format_bytes(partition_usage.used)} ({partition_usage.percent:.1f}%) {status}",
                        f"   📉 Free: {format_bytes(partition_usage.free)}",
                        ""
                    ])
                except:
                    continue

            report_lines.extend([
                "="*50,
                "📊 Advanced Raspberry Pi Monitoring System"
            ])

            return "\\n".join(report_lines)

        except Exception as e:
            self.logger.error(f"Error getting disk report: {e}")
            return f"❌ Error getting disk information: {e}"
'''

# Basic Temperature report
temp_report_method = '''
    @safe_execute
    async def get_temperature_report(self) -> str:
        """Get temperature report"""
        try:
            from datetime import datetime

            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Get CPU temperature
            try:
                with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                    temp = float(f.read().strip()) / 1000

                status = "🟢"
                status_text = "Normal"
                if temp > 75:
                    status = "🔴"
                    status_text = "Critical"
                elif temp > 60:
                    status = "🟡"
                    status_text = "High"
                elif temp > 40:
                    status = "🔵"
                    status_text = "Warm"

                temp_str = f"{temp:.2f}°C"
            except:
                temp = 0
                temp_str = "Unknown"
                status = "⚪"
                status_text = "Unknown"

            report = f'''🌡️ TEMPERATURE MONITORING REPORT
{"="*50}
📅 Generated: {now}

🔥 CPU TEMPERATURE
{"-"*30}
{status} Temperature: {temp_str}
📊 Status: {status_text}

{"="*50}
📊 Advanced Raspberry Pi Monitoring System'''

            return report

        except Exception as e:
            self.logger.error(f"Error getting temperature report: {e}")
            return f"❌ Error getting temperature: {e}"
'''

# Write the fixes to files
def apply_fixes():

    # Fix SystemMonitor
    with open('modules/system_monitor.py', 'r') as f:
        content = f.read()

    # Replace the existing get_full_status method
    if 'async def get_full_status(' in content:
        # Find and replace the method
        lines = content.split('\\n')
        new_lines = []
        in_method = False
        indent_level = 0

        for line in lines:
            if 'async def get_full_status(' in line:
                in_method = True
                indent_level = len(line) - len(line.lstrip())
                # Add the new method
                new_lines.extend(system_status_method.split('\\n'))
                continue
            elif in_method:
                # Check if we're still in the method
                if line.strip() and not line.startswith(' ' * (indent_level + 1)) and not line.startswith('    @'):
                    in_method = False
                    new_lines.append(line)
                elif line.strip().startswith('async def ') or line.strip().startswith('def '):
                    in_method = False
                    new_lines.append(line)
                # Skip lines inside the old method
            else:
                new_lines.append(line)

        with open('modules/system_monitor.py', 'w') as f:
            f.write('\\n'.join(new_lines))

    # Similar fixes for other modules...
    # This is a simplified approach - add the methods at the end of each class

    modules_to_fix = [
        ('modules/cpu_monitor.py', cpu_report_method),
        ('modules/memory_monitor.py', memory_report_method),
        ('modules/disk_monitor.py', disk_report_method),
        ('modules/temperature_monitor.py', temp_report_method),
    ]

    for module_file, method_code in modules_to_fix:
        if os.path.exists(module_file):
            with open(module_file, 'r') as f:
                content = f.read()

            # Simple approach: replace the existing method if it exists
            if 'async def get_detailed_report(' in content or 'async def get_temperature_report(' in content:
                # Find the cleanup method and insert before it
                if 'async def cleanup(' in content:
                    content = content.replace('    async def cleanup(', method_code + '\\n    async def cleanup(')
                else:
                    content += method_code

                with open(module_file, 'w') as f:
                    f.write(content)

    print("✅ Applied basic working methods to all monitoring classes")

if __name__ == "__main__":
    apply_fixes()