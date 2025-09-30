#!/usr/bin/env python3
"""
Comprehensive Test Script for MOPA System Modules
Tests all modules that were reported with errors
"""

import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

async def test_all_modules():
    """Test all MOPA system modules"""
    print(f"{BLUE}{'=' * 60}{RESET}")
    print(f"{BLUE}MOPA SYSTEM MODULE TESTING{RESET}")
    print(f"{BLUE}{'=' * 60}{RESET}\n")

    results = {}

    # 1. Test SystemMonitor
    print(f"{YELLOW}1. Testing SystemMonitor (Status Command)...{RESET}")
    try:
        from modules.system_monitor import SystemMonitor
        sm = SystemMonitor()
        await sm.initialize()
        status = await sm.get_full_status()
        if status and len(status) > 0:
            print(f"{GREEN}   ✅ SystemMonitor: WORKING{RESET}")
            print(f"   📊 Status report: {len(status)} characters generated")
            results['SystemMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ SystemMonitor: No data returned{RESET}")
            results['SystemMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ SystemMonitor: {str(e)}{RESET}")
        results['SystemMonitor'] = f"❌ ERROR: {str(e)}"

    # 2. Test TemperatureMonitor
    print(f"\n{YELLOW}2. Testing TemperatureMonitor...{RESET}")
    try:
        from modules.temperature_monitor import TemperatureMonitor
        tm = TemperatureMonitor()
        await tm.initialize()
        report = await tm.get_temperature_report()
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ TemperatureMonitor: WORKING{RESET}")
            print(f"   🌡️ Temperature report: {len(report)} characters generated")
            # Check for potential parsing issues
            if '°' in report:
                print(f"   ⚠️  Note: Contains degree symbol (may need escaping)")
            results['TemperatureMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ TemperatureMonitor: No data returned{RESET}")
            results['TemperatureMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ TemperatureMonitor: {str(e)}{RESET}")
        results['TemperatureMonitor'] = f"❌ ERROR: {str(e)}"

    # 3. Test MemoryMonitor
    print(f"\n{YELLOW}3. Testing MemoryMonitor...{RESET}")
    try:
        from modules.memory_monitor import MemoryMonitor
        mm = MemoryMonitor()
        await mm.initialize()
        report = await mm.get_detailed_report()
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ MemoryMonitor: WORKING{RESET}")
            print(f"   📈 Memory report: {len(report)} characters generated")
            results['MemoryMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ MemoryMonitor: No data returned{RESET}")
            results['MemoryMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ MemoryMonitor: {str(e)}{RESET}")
        results['MemoryMonitor'] = f"❌ ERROR: {str(e)}"

    # 4. Test NetworkMonitor
    print(f"\n{YELLOW}4. Testing NetworkMonitor...{RESET}")
    try:
        from modules.network_monitor import NetworkMonitor
        nm = NetworkMonitor()
        await nm.initialize()
        report = await nm.get_detailed_report()
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ NetworkMonitor: WORKING{RESET}")
            print(f"   🌐 Network report: {len(report)} characters generated")
            results['NetworkMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ NetworkMonitor: No data returned{RESET}")
            results['NetworkMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ NetworkMonitor: {str(e)}{RESET}")
        results['NetworkMonitor'] = f"❌ ERROR: {str(e)}"

    # 5. Test ProcessMonitor
    print(f"\n{YELLOW}5. Testing ProcessMonitor...{RESET}")
    try:
        from modules.process_monitor import ProcessMonitor
        pm = ProcessMonitor()
        await pm.initialize()
        report = await pm.get_process_summary()  # Fixed method name
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ ProcessMonitor: WORKING{RESET}")
            print(f"   🔄 Process report: {len(report)} characters generated")
            results['ProcessMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ ProcessMonitor: No data returned{RESET}")
            results['ProcessMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ ProcessMonitor: {str(e)}{RESET}")
        results['ProcessMonitor'] = f"❌ ERROR: {str(e)}"

    # 6. Test ServiceMonitor
    print(f"\n{YELLOW}6. Testing ServiceMonitor...{RESET}")
    try:
        from modules.service_monitor import ServiceMonitor
        svm = ServiceMonitor()
        await svm.initialize()
        report = await svm.get_critical_services_status()  # Fixed method name
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ ServiceMonitor: WORKING{RESET}")
            print(f"   ⚙️ Service report: {len(report)} characters generated")
            results['ServiceMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ ServiceMonitor: No data returned{RESET}")
            results['ServiceMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ ServiceMonitor: {str(e)}{RESET}")
        results['ServiceMonitor'] = f"❌ ERROR: {str(e)}"

    # 7. Test SecurityMonitor
    print(f"\n{YELLOW}7. Testing SecurityMonitor...{RESET}")
    try:
        from modules.security_monitor import SecurityMonitor
        sec = SecurityMonitor()
        await sec.initialize()
        report = await sec.get_security_report()
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ SecurityMonitor: WORKING{RESET}")
            print(f"   🛡️ Security report: {len(report)} characters generated")
            results['SecurityMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ SecurityMonitor: No data returned{RESET}")
            results['SecurityMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ SecurityMonitor: {str(e)}{RESET}")
        results['SecurityMonitor'] = f"❌ ERROR: {str(e)}"

    # 8. Test UserManager
    print(f"\n{YELLOW}8. Testing UserManager...{RESET}")
    try:
        from modules.user_manager import UserManager
        um = UserManager()
        await um.initialize()
        report = await um.get_users_report()
        if report and len(report) > 0:
            print(f"{GREEN}   ✅ UserManager: WORKING{RESET}")
            print(f"   👥 User report: {len(report)} characters generated")
            results['UserManager'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ UserManager: No data returned{RESET}")
            results['UserManager'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ UserManager: {str(e)}{RESET}")
        results['UserManager'] = f"❌ ERROR: {str(e)}"

    # 9. Test GPIOMonitor (Bonus - new feature)
    print(f"\n{YELLOW}9. Testing GPIOMonitor (Including Buzzer)...{RESET}")
    try:
        from modules.gpio_monitor import GPIOMonitor
        gpio = GPIOMonitor()
        await gpio.initialize()

        # Test GPIO status
        gpio_report = await gpio.get_gpio_report()

        # Test buzzer status
        buzzer_status = await gpio.get_buzzer_status()

        if gpio_report and buzzer_status:
            print(f"{GREEN}   ✅ GPIOMonitor: WORKING{RESET}")
            print(f"   🔌 GPIO report: {len(gpio_report)} characters generated")
            print(f"   🔊 Buzzer functionality: Available")
            results['GPIOMonitor'] = "✅ WORKING"
        else:
            print(f"{RED}   ❌ GPIOMonitor: No data returned{RESET}")
            results['GPIOMonitor'] = "❌ FAILED"
    except Exception as e:
        print(f"{RED}   ❌ GPIOMonitor: {str(e)}{RESET}")
        results['GPIOMonitor'] = f"❌ ERROR: {str(e)}"

    # Print summary
    print(f"\n{BLUE}{'=' * 60}{RESET}")
    print(f"{BLUE}TEST RESULTS SUMMARY{RESET}")
    print(f"{BLUE}{'=' * 60}{RESET}\n")

    working_count = sum(1 for v in results.values() if "✅ WORKING" in v)
    failed_count = len(results) - working_count

    for module, status in results.items():
        print(f"   {module:<20}: {status}")

    print(f"\n{BLUE}{'=' * 60}{RESET}")
    print(f"{GREEN}✅ Working Modules: {working_count}/{len(results)}{RESET}")
    if failed_count > 0:
        print(f"{RED}❌ Failed Modules: {failed_count}/{len(results)}{RESET}")
    else:
        print(f"{GREEN}🎉 ALL MODULES ARE WORKING CORRECTLY!{RESET}")
    print(f"{BLUE}{'=' * 60}{RESET}")

    return working_count == len(results)

async def main():
    """Main function to run tests"""
    try:
        all_working = await test_all_modules()

        if all_working:
            print(f"\n{GREEN}✨ MOPA System is fully operational!{RESET}")
            print(f"{GREEN}🔊 Buzzer control is ready to use!{RESET}")
            print(f"{GREEN}🔌 GPIO control is available!{RESET}")
            return 0
        else:
            print(f"\n{YELLOW}⚠️ Some modules need attention{RESET}")
            return 1

    except Exception as e:
        print(f"\n{RED}Fatal error during testing: {str(e)}{RESET}")
        return 2

if __name__ == "__main__":
    exit_code = asyncio.run(main())