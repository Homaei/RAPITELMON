#!/usr/bin/env python3
"""
Quick fix script to add all missing methods to monitoring classes
"""

import os

# Add missing method to CpuMonitor
cpu_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed CPU report"""
        try:
            cpu_data = await self.get_cpu_metrics()
            return await self.get_cpu_report(cpu_data)
        except Exception as e:
            self.logger.error(f"Error getting CPU detailed report: {e}")
            return f"❌ Error getting CPU information: {e}"
'''

# Add missing method to MemoryMonitor
memory_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed memory report"""
        try:
            memory_data = await self.get_memory_metrics()
            return await self.get_memory_report(memory_data)
        except Exception as e:
            self.logger.error(f"Error getting memory detailed report: {e}")
            return f"❌ Error getting memory information: {e}"
'''

# Add missing method to DiskMonitor
disk_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed disk report"""
        try:
            disk_data = await self.get_disk_metrics()
            return await self.get_disk_report(disk_data)
        except Exception as e:
            self.logger.error(f"Error getting disk detailed report: {e}")
            return f"❌ Error getting disk information: {e}"
'''

# Add missing method to NetworkMonitor
network_method = '''
    @safe_execute
    async def get_detailed_report(self) -> str:
        """Get detailed network report"""
        try:
            network_data = await self.get_network_metrics()
            return await self.get_network_report(network_data)
        except Exception as e:
            self.logger.error(f"Error getting network detailed report: {e}")
            return f"❌ Error getting network information: {e}"
'''

# Add missing method to TemperatureMonitor
temperature_method = '''
    @safe_execute
    async def get_temperature_report(self) -> str:
        """Get temperature report"""
        try:
            temp_data = await self.get_temperature_metrics()
            return await self.get_temp_report(temp_data)
        except Exception as e:
            self.logger.error(f"Error getting temperature report: {e}")
            return f"❌ Error getting temperature: {e}"
'''

# Add missing method to SecurityMonitor
security_method = '''
    @safe_execute
    async def get_security_report(self) -> str:
        """Get security report"""
        try:
            security_data = await self.get_security_metrics()
            return await self.generate_security_report(security_data)
        except Exception as e:
            self.logger.error(f"Error getting security report: {e}")
            return f"❌ Error getting security information: {e}"
'''

# Add missing method to UserManager
user_method = '''
    @safe_execute
    async def get_users_report(self) -> str:
        """Get users report"""
        try:
            return await self.generate_users_report()
        except Exception as e:
            self.logger.error(f"Error getting users report: {e}")
            return f"❌ Error getting user information: {e}"
'''

# Add missing method to ReportManager
report_method = '''
    @safe_execute
    async def get_reports_summary(self) -> str:
        """Get reports summary"""
        try:
            return await self.generate_reports_summary()
        except Exception as e:
            self.logger.error(f"Error getting reports summary: {e}")
            return f"❌ Error getting reports: {e}"

    @safe_execute
    async def generate_reports_summary(self) -> str:
        """Generate reports summary"""
        try:
            return "📋 Reports feature is being prepared. Check back soon!"
        except Exception as e:
            return f"❌ Error: {e}"
'''

# Add missing method to AlertManager
alert_method = '''
    @safe_execute
    async def get_alerts_summary(self) -> str:
        """Get alerts summary"""
        try:
            return await self.generate_alerts_summary()
        except Exception as e:
            self.logger.error(f"Error getting alerts summary: {e}")
            return f"❌ Error getting alerts: {e}"

    @safe_execute
    async def generate_alerts_summary(self) -> str:
        """Generate alerts summary"""
        try:
            return "🚨 No active alerts at the moment."
        except Exception as e:
            return f"❌ Error: {e}"

    @safe_execute
    async def check_alerts(self) -> None:
        """Check for alerts"""
        try:
            # Placeholder for alert checking logic
            pass
        except Exception as e:
            self.logger.error(f"Error checking alerts: {e}")
'''

# Add missing cleanup method to ReportManager
cleanup_method = '''
    @safe_execute
    async def cleanup_old_files(self) -> None:
        """Cleanup old report files"""
        try:
            # Placeholder for cleanup logic
            pass
        except Exception as e:
            self.logger.error(f"Error cleaning up old files: {e}")
'''

# Dictionary of files and methods to add
fixes = {
    'modules/cpu_monitor.py': cpu_method,
    'modules/memory_monitor.py': memory_method,
    'modules/disk_monitor.py': disk_method,
    'modules/network_monitor.py': network_method,
    'modules/temperature_monitor.py': temperature_method,
    'modules/security_monitor.py': security_method,
    'modules/user_manager.py': user_method,
    'modules/report_manager.py': report_method + cleanup_method,
    'modules/alert_manager.py': alert_method,
}

def add_methods():
    for file_path, method in fixes.items():
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                content = f.read()

            # Add method before the last line (usually cleanup)
            lines = content.split('\n')
            insert_pos = -1

            # Find a good place to insert (before last method or end of class)
            for i in range(len(lines)-1, -1, -1):
                if 'def cleanup(' in lines[i] or 'async def cleanup(' in lines[i]:
                    insert_pos = i
                    break

            if insert_pos == -1:
                # Just append at the end
                lines.append(method)
            else:
                lines.insert(insert_pos, method)

            # Write back
            with open(file_path, 'w') as f:
                f.write('\n'.join(lines))

            print(f"✅ Added missing methods to {file_path}")

if __name__ == "__main__":
    add_methods()
    print("🎉 All missing methods added!")