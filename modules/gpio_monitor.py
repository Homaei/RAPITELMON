"""
GPIO Monitor Module - Comprehensive GPIO control for Raspberry Pi 4B

Author: Hubert Homaei
GitHub: github.com/homaei
Email: homaei@ieee.org
Description: This module provides comprehensive GPIO control and monitoring capabilities for Raspberry Pi 4B including digital I/O, PWM, SPI, I2C, and hardware interfacing.
License: For educational and personal use
"""

import asyncio
import logging
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path

# Try to import GPIO libraries (graceful degradation on non-Pi systems)
try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False
    class MockGPIO:
        """Mock GPIO class for testing on non-Pi systems"""
        BCM = "BCM"
        BOARD = "BOARD"
        IN = "IN"
        OUT = "OUT"
        HIGH = 1
        LOW = 0
        PUD_UP = "PUD_UP"
        PUD_DOWN = "PUD_DOWN"
        PUD_OFF = "PUD_OFF"
        RISING = "RISING"
        FALLING = "FALLING"
        BOTH = "BOTH"

        @staticmethod
        def setmode(mode): pass
        @staticmethod
        def setup(pin, mode, **kwargs): pass
        @staticmethod
        def output(pin, state): pass
        @staticmethod
        def input(pin): return 0
        @staticmethod
        def cleanup(): pass
        @staticmethod
        def PWM(pin, frequency): return MockPWM()
        @staticmethod
        def add_event_detect(pin, edge, **kwargs): pass
        @staticmethod
        def remove_event_detect(pin): pass

    class MockPWM:
        def start(self, duty_cycle): pass
        def ChangeDutyCycle(self, duty_cycle): pass
        def ChangeFrequency(self, frequency): pass
        def stop(self): pass

    GPIO = MockGPIO()

# Try to import additional GPIO libraries
try:
    import gpiozero
    GPIOZERO_AVAILABLE = True
except ImportError:
    GPIOZERO_AVAILABLE = False

try:
    import spidev
    SPI_AVAILABLE = True
except ImportError:
    SPI_AVAILABLE = False

try:
    import smbus
    I2C_AVAILABLE = True
except ImportError:
    I2C_AVAILABLE = False

from config.settings import THRESHOLDS, MONITORING_CONFIG, EMOJIS, DATA_DIR
from utils.helpers import safe_execute, format_time

logger = logging.getLogger('monitoring.gpio')

@dataclass
class PinConfig:
    """Configuration for a GPIO pin"""
    pin: int
    mode: str  # 'input', 'output', 'pwm'
    state: Union[int, float]  # Digital state (0/1) or PWM duty cycle (0-100)
    pull_up_down: Optional[str] = None  # 'up', 'down', 'off'
    frequency: Optional[int] = None  # For PWM pins
    description: str = ""
    last_updated: Optional[datetime] = None

@dataclass
class GPIOStatus:
    """Current GPIO system status"""
    mode: str
    active_pins: List[int]
    input_pins: List[int]
    output_pins: List[int]
    pwm_pins: List[int]
    interrupt_pins: List[int]
    pin_states: Dict[int, Any]
    system_ready: bool
    last_update: datetime

class GPIOMonitor:
    """Comprehensive GPIO monitoring and control for Raspberry Pi 4B"""

    # Raspberry Pi 4B GPIO pin definitions
    ALL_GPIO_PINS = list(range(2, 28))  # GPIO pins 2-27 available on Pi 4B
    POWER_PINS = [1, 2, 4, 6, 9, 14, 17, 20, 25, 30, 34, 39]  # 3.3V, 5V, GND pins
    SPI_PINS = [7, 8, 9, 10, 11]  # SPI0 pins
    I2C_PINS = [2, 3]  # I2C1 pins (SDA, SCL)
    UART_PINS = [14, 15]  # UART pins (TXD, RXD)

    def __init__(self):
        """Initialize the GPIO monitor"""
        self.logger = logger
        self.gpio_available = GPIO_AVAILABLE
        self.gpiozero_available = GPIOZERO_AVAILABLE
        self.spi_available = SPI_AVAILABLE
        self.i2c_available = I2C_AVAILABLE

        # Pin management
        self.pin_configs: Dict[int, PinConfig] = {}
        self.pwm_objects: Dict[int, Any] = {}
        self.interrupt_callbacks: Dict[int, callable] = {}

        # State tracking
        self.gpio_mode = None
        self.initialized = False
        self.monitoring_active = False

        # File paths
        self.gpio_config_file = DATA_DIR / "gpio_config.json"
        self.gpio_log_file = DATA_DIR / "logs" / "gpio.log"

        # Safety limits
        self.max_pwm_frequency = 25000  # 25kHz max
        self.max_active_pins = 20

        # Buzzer configuration
        self.buzzer_pin = None
        self.buzzer_active = False

    async def initialize(self) -> bool:
        """Initialize the GPIO monitor"""
        try:
            self.logger.info("🚀 Initializing GPIO Monitor...")

            if not self.gpio_available:
                self.logger.warning("⚠️ RPi.GPIO not available - running in simulation mode")
                self.initialized = True
                return True

            # Set GPIO mode to BCM (Broadcom pin numbering)
            GPIO.setmode(GPIO.BCM)
            self.gpio_mode = "BCM"

            # Load saved pin configurations
            await self._load_pin_configs()

            # Initialize configured pins
            await self._initialize_pins()

            self.initialized = True
            self.logger.info("✅ GPIO Monitor initialized successfully")
            return True

        except Exception as e:
            self.logger.error(f"❌ Failed to initialize GPIO Monitor: {str(e)}")
            return False

    async def _load_pin_configs(self):
        """Load pin configurations from file"""
        try:
            if self.gpio_config_file.exists():
                with open(self.gpio_config_file, 'r') as f:
                    configs = json.load(f)
                    for pin_str, config_dict in configs.items():
                        pin = int(pin_str)
                        config = PinConfig(**config_dict)
                        if config.last_updated:
                            config.last_updated = datetime.fromisoformat(config.last_updated)
                        self.pin_configs[pin] = config
                self.logger.info(f"📂 Loaded {len(self.pin_configs)} pin configurations")
        except Exception as e:
            self.logger.error(f"Error loading pin configs: {str(e)}")

    async def _save_pin_configs(self):
        """Save pin configurations to file"""
        try:
            configs = {}
            for pin, config in self.pin_configs.items():
                config_dict = asdict(config)
                if config_dict['last_updated']:
                    config_dict['last_updated'] = config.last_updated.isoformat()
                configs[str(pin)] = config_dict

            with open(self.gpio_config_file, 'w') as f:
                json.dump(configs, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving pin configs: {str(e)}")

    async def _initialize_pins(self):
        """Initialize all configured pins"""
        if not self.gpio_available:
            return

        for pin, config in self.pin_configs.items():
            try:
                await self._setup_pin(pin, config)
            except Exception as e:
                self.logger.error(f"Error initializing pin {pin}: {str(e)}")

    async def _setup_pin(self, pin: int, config: PinConfig):
        """Setup a single GPIO pin"""
        if not self.gpio_available:
            return

        try:
            if config.mode == 'input':
                pud = GPIO.PUD_OFF
                if config.pull_up_down == 'up':
                    pud = GPIO.PUD_UP
                elif config.pull_up_down == 'down':
                    pud = GPIO.PUD_DOWN

                GPIO.setup(pin, GPIO.IN, pull_up_down=pud)

            elif config.mode == 'output':
                GPIO.setup(pin, GPIO.OUT)
                GPIO.output(pin, int(config.state))

            elif config.mode == 'pwm':
                GPIO.setup(pin, GPIO.OUT)
                frequency = config.frequency or 1000
                pwm = GPIO.PWM(pin, frequency)
                pwm.start(config.state)
                self.pwm_objects[pin] = pwm

            config.last_updated = datetime.now()

        except Exception as e:
            self.logger.error(f"Error setting up pin {pin}: {str(e)}")

    # Pin Control Methods

    async def set_pin_mode(self, pin: int, mode: str, **kwargs) -> Dict[str, Any]:
        """Set GPIO pin mode (input, output, pwm)"""
        try:
            if not self._validate_pin(pin):
                return {"success": False, "error": f"Invalid pin number: {pin}"}

            if mode not in ['input', 'output', 'pwm']:
                return {"success": False, "error": f"Invalid mode: {mode}"}

            # Clean up existing configuration
            if pin in self.pin_configs:
                await self._cleanup_pin(pin)

            # Create new configuration
            config = PinConfig(
                pin=pin,
                mode=mode,
                state=kwargs.get('initial_state', 0),
                pull_up_down=kwargs.get('pull_up_down'),
                frequency=kwargs.get('frequency', 1000),
                description=kwargs.get('description', f"Pin {pin} - {mode}"),
                last_updated=datetime.now()
            )

            # Setup the pin
            await self._setup_pin(pin, config)
            self.pin_configs[pin] = config

            # Save configuration
            await self._save_pin_configs()

            return {
                "success": True,
                "pin": pin,
                "mode": mode,
                "config": asdict(config)
            }

        except Exception as e:
            self.logger.error(f"Error setting pin mode: {str(e)}")
            return {"success": False, "error": str(e)}

    async def digital_write(self, pin: int, state: int) -> Dict[str, Any]:
        """Write digital value to output pin"""
        try:
            if not self._validate_pin(pin):
                return {"success": False, "error": f"Invalid pin number: {pin}"}

            if pin not in self.pin_configs:
                return {"success": False, "error": f"Pin {pin} not configured"}

            config = self.pin_configs[pin]
            if config.mode != 'output':
                return {"success": False, "error": f"Pin {pin} is not configured as output"}

            if state not in [0, 1]:
                return {"success": False, "error": "State must be 0 or 1"}

            if self.gpio_available:
                GPIO.output(pin, state)

            config.state = state
            config.last_updated = datetime.now()
            await self._save_pin_configs()

            return {
                "success": True,
                "pin": pin,
                "state": state,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"Error writing to pin {pin}: {str(e)}")
            return {"success": False, "error": str(e)}

    async def digital_read(self, pin: int) -> Dict[str, Any]:
        """Read digital value from input pin"""
        try:
            if not self._validate_pin(pin):
                return {"success": False, "error": f"Invalid pin number: {pin}"}

            if pin not in self.pin_configs:
                return {"success": False, "error": f"Pin {pin} not configured"}

            config = self.pin_configs[pin]
            if config.mode != 'input':
                return {"success": False, "error": f"Pin {pin} is not configured as input"}

            if self.gpio_available:
                state = GPIO.input(pin)
            else:
                state = 0  # Simulation mode

            config.state = state
            config.last_updated = datetime.now()

            return {
                "success": True,
                "pin": pin,
                "state": state,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"Error reading from pin {pin}: {str(e)}")
            return {"success": False, "error": str(e)}

    async def pwm_control(self, pin: int, duty_cycle: float, frequency: Optional[int] = None) -> Dict[str, Any]:
        """Control PWM output on pin"""
        try:
            if not self._validate_pin(pin):
                return {"success": False, "error": f"Invalid pin number: {pin}"}

            if pin not in self.pin_configs:
                return {"success": False, "error": f"Pin {pin} not configured"}

            config = self.pin_configs[pin]
            if config.mode != 'pwm':
                return {"success": False, "error": f"Pin {pin} is not configured as PWM"}

            if not (0 <= duty_cycle <= 100):
                return {"success": False, "error": "Duty cycle must be between 0-100"}

            if frequency and not (1 <= frequency <= self.max_pwm_frequency):
                return {"success": False, "error": f"Frequency must be between 1-{self.max_pwm_frequency} Hz"}

            if self.gpio_available and pin in self.pwm_objects:
                pwm = self.pwm_objects[pin]
                if frequency and frequency != config.frequency:
                    pwm.ChangeFrequency(frequency)
                    config.frequency = frequency
                pwm.ChangeDutyCycle(duty_cycle)

            config.state = duty_cycle
            config.last_updated = datetime.now()
            await self._save_pin_configs()

            return {
                "success": True,
                "pin": pin,
                "duty_cycle": duty_cycle,
                "frequency": config.frequency,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"Error controlling PWM on pin {pin}: {str(e)}")
            return {"success": False, "error": str(e)}

    async def read_all_pins(self) -> Dict[str, Any]:
        """Read state of all configured pins"""
        try:
            pin_states = {}

            for pin, config in self.pin_configs.items():
                if config.mode == 'input':
                    result = await self.digital_read(pin)
                    if result["success"]:
                        pin_states[pin] = {
                            "mode": config.mode,
                            "state": result["state"],
                            "description": config.description,
                            "last_updated": config.last_updated.isoformat() if config.last_updated else None
                        }
                else:
                    pin_states[pin] = {
                        "mode": config.mode,
                        "state": config.state,
                        "description": config.description,
                        "last_updated": config.last_updated.isoformat() if config.last_updated else None
                    }

            return {
                "success": True,
                "pin_count": len(pin_states),
                "pins": pin_states,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            self.logger.error(f"Error reading all pins: {str(e)}")
            return {"success": False, "error": str(e)}

    async def cleanup_pin(self, pin: int) -> Dict[str, Any]:
        """Clean up and remove pin configuration"""
        try:
            if pin not in self.pin_configs:
                return {"success": False, "error": f"Pin {pin} not configured"}

            await self._cleanup_pin(pin)
            del self.pin_configs[pin]
            await self._save_pin_configs()

            return {
                "success": True,
                "pin": pin,
                "message": f"Pin {pin} cleaned up successfully"
            }

        except Exception as e:
            self.logger.error(f"Error cleaning up pin {pin}: {str(e)}")
            return {"success": False, "error": str(e)}

    async def _cleanup_pin(self, pin: int):
        """Internal method to cleanup a single pin"""
        try:
            # Stop PWM if active
            if pin in self.pwm_objects:
                self.pwm_objects[pin].stop()
                del self.pwm_objects[pin]

            # Remove interrupt if set
            if pin in self.interrupt_callbacks:
                if self.gpio_available:
                    GPIO.remove_event_detect(pin)
                del self.interrupt_callbacks[pin]

        except Exception as e:
            self.logger.error(f"Error in pin cleanup: {str(e)}")

    async def cleanup_all(self) -> Dict[str, Any]:
        """Clean up all GPIO pins and reset system"""
        try:
            # Clean up all pins
            for pin in list(self.pin_configs.keys()):
                await self._cleanup_pin(pin)

            # Clear configurations
            self.pin_configs.clear()
            self.pwm_objects.clear()
            self.interrupt_callbacks.clear()

            # GPIO cleanup
            if self.gpio_available:
                GPIO.cleanup()

            # Save empty configuration
            await self._save_pin_configs()

            self.initialized = False

            return {
                "success": True,
                "message": "All GPIO pins cleaned up successfully"
            }

        except Exception as e:
            self.logger.error(f"Error in GPIO cleanup: {str(e)}")
            return {"success": False, "error": str(e)}

    # Buzzer Control Methods

    async def setup_buzzer(self, pin: int) -> Dict[str, Any]:
        """Setup buzzer on specified GPIO pin"""
        try:
            if not self._validate_pin(pin):
                return {"success": False, "error": f"Invalid pin number: {pin}"}

            # Check if pin is already in use for something else
            if pin in self.pin_configs and self.pin_configs[pin].mode != 'output':
                return {"success": False, "error": f"Pin {pin} is already configured for {self.pin_configs[pin].mode}"}

            # Setup pin as output for buzzer
            result = await self.set_pin_mode(pin, 'output', description=f"Buzzer on pin {pin}")

            if result["success"]:
                self.buzzer_pin = pin
                self.logger.info(f"Buzzer configured on pin {pin}")
                return {
                    "success": True,
                    "pin": pin,
                    "message": f"Buzzer setup on pin {pin}"
                }
            else:
                return result

        except Exception as e:
            self.logger.error(f"Error setting up buzzer: {str(e)}")
            return {"success": False, "error": str(e)}

    async def buzzer_beep(self, duration: float = 0.5, count: int = 1, interval: float = 0.2) -> Dict[str, Any]:
        """Make buzzer beep with specified pattern"""
        try:
            if self.buzzer_pin is None:
                return {"success": False, "error": "Buzzer not configured. Use setup_buzzer first."}

            if self.buzzer_active:
                return {"success": False, "error": "Buzzer is already active"}

            if count < 1 or count > 20:
                return {"success": False, "error": "Count must be between 1 and 20"}

            if duration < 0.1 or duration > 5.0:
                return {"success": False, "error": "Duration must be between 0.1 and 5.0 seconds"}

            if interval < 0.1 or interval > 2.0:
                return {"success": False, "error": "Interval must be between 0.1 and 2.0 seconds"}

            self.buzzer_active = True

            try:
                for i in range(count):
                    # Turn buzzer ON
                    await self.digital_write(self.buzzer_pin, 1)
                    await asyncio.sleep(duration)

                    # Turn buzzer OFF
                    await self.digital_write(self.buzzer_pin, 0)

                    # Wait between beeps (except for last beep)
                    if i < count - 1:
                        await asyncio.sleep(interval)

                return {
                    "success": True,
                    "pin": self.buzzer_pin,
                    "pattern": f"{count} beep(s), {duration}s duration, {interval}s interval",
                    "total_time": (count * duration) + ((count - 1) * interval)
                }

            finally:
                self.buzzer_active = False

        except Exception as e:
            self.buzzer_active = False
            self.logger.error(f"Error controlling buzzer: {str(e)}")
            return {"success": False, "error": str(e)}

    async def buzzer_on(self) -> Dict[str, Any]:
        """Turn buzzer on continuously"""
        try:
            if self.buzzer_pin is None:
                return {"success": False, "error": "Buzzer not configured. Use setup_buzzer first."}

            result = await self.digital_write(self.buzzer_pin, 1)
            if result["success"]:
                self.buzzer_active = True
                return {
                    "success": True,
                    "pin": self.buzzer_pin,
                    "message": "Buzzer turned ON"
                }
            else:
                return result

        except Exception as e:
            self.logger.error(f"Error turning buzzer on: {str(e)}")
            return {"success": False, "error": str(e)}

    async def buzzer_off(self) -> Dict[str, Any]:
        """Turn buzzer off"""
        try:
            if self.buzzer_pin is None:
                return {"success": False, "error": "Buzzer not configured. Use setup_buzzer first."}

            result = await self.digital_write(self.buzzer_pin, 0)
            if result["success"]:
                self.buzzer_active = False
                return {
                    "success": True,
                    "pin": self.buzzer_pin,
                    "message": "Buzzer turned OFF"
                }
            else:
                return result

        except Exception as e:
            self.logger.error(f"Error turning buzzer off: {str(e)}")
            return {"success": False, "error": str(e)}

    async def buzzer_pattern(self, pattern_name: str) -> Dict[str, Any]:
        """Play predefined buzzer patterns"""
        patterns = {
            "short": {"duration": 0.1, "count": 1, "interval": 0.1},
            "long": {"duration": 1.0, "count": 1, "interval": 0.1},
            "double": {"duration": 0.2, "count": 2, "interval": 0.2},
            "triple": {"duration": 0.2, "count": 3, "interval": 0.2},
            "rapid": {"duration": 0.1, "count": 5, "interval": 0.1},
            "sos": {"duration": 0.2, "count": 3, "interval": 0.2},  # Short-Short-Short
            "alert": {"duration": 0.5, "count": 3, "interval": 0.5},
            "notification": {"duration": 0.3, "count": 2, "interval": 0.3}
        }

        if pattern_name not in patterns:
            return {
                "success": False,
                "error": f"Unknown pattern. Available: {', '.join(patterns.keys())}"
            }

        pattern = patterns[pattern_name]

        # Special handling for SOS pattern (3 short, 3 long, 3 short)
        if pattern_name == "sos":
            try:
                if self.buzzer_pin is None:
                    return {"success": False, "error": "Buzzer not configured. Use setup_buzzer first."}

                self.buzzer_active = True

                # 3 short beeps
                for i in range(3):
                    await self.digital_write(self.buzzer_pin, 1)
                    await asyncio.sleep(0.2)
                    await self.digital_write(self.buzzer_pin, 0)
                    if i < 2: await asyncio.sleep(0.2)

                await asyncio.sleep(0.5)  # Pause between groups

                # 3 long beeps
                for i in range(3):
                    await self.digital_write(self.buzzer_pin, 1)
                    await asyncio.sleep(0.6)
                    await self.digital_write(self.buzzer_pin, 0)
                    if i < 2: await asyncio.sleep(0.2)

                await asyncio.sleep(0.5)  # Pause between groups

                # 3 short beeps
                for i in range(3):
                    await self.digital_write(self.buzzer_pin, 1)
                    await asyncio.sleep(0.2)
                    await self.digital_write(self.buzzer_pin, 0)
                    if i < 2: await asyncio.sleep(0.2)

                self.buzzer_active = False

                return {
                    "success": True,
                    "pin": self.buzzer_pin,
                    "pattern": "SOS (... --- ...)",
                    "message": "SOS pattern completed"
                }

            except Exception as e:
                self.buzzer_active = False
                self.logger.error(f"Error playing SOS pattern: {str(e)}")
                return {"success": False, "error": str(e)}

        else:
            result = await self.buzzer_beep(
                duration=pattern["duration"],
                count=pattern["count"],
                interval=pattern["interval"]
            )
            if result["success"]:
                result["pattern_name"] = pattern_name
            return result

    async def get_buzzer_status(self) -> Dict[str, Any]:
        """Get buzzer configuration and status"""
        try:
            return {
                "buzzer_configured": self.buzzer_pin is not None,
                "buzzer_pin": self.buzzer_pin,
                "buzzer_active": self.buzzer_active,
                "buzzer_state": self.pin_configs[self.buzzer_pin].state if self.buzzer_pin and self.buzzer_pin in self.pin_configs else None,
                "available_patterns": ["short", "long", "double", "triple", "rapid", "sos", "alert", "notification"]
            }
        except Exception as e:
            self.logger.error(f"Error getting buzzer status: {str(e)}")
            return {"success": False, "error": str(e)}

    # Utility and Information Methods

    def _validate_pin(self, pin: int) -> bool:
        """Validate GPIO pin number"""
        return pin in self.ALL_GPIO_PINS

    async def get_gpio_status(self) -> GPIOStatus:
        """Get comprehensive GPIO system status"""
        try:
            active_pins = list(self.pin_configs.keys())
            input_pins = [pin for pin, config in self.pin_configs.items() if config.mode == 'input']
            output_pins = [pin for pin, config in self.pin_configs.items() if config.mode == 'output']
            pwm_pins = [pin for pin, config in self.pin_configs.items() if config.mode == 'pwm']
            interrupt_pins = list(self.interrupt_callbacks.keys())

            pin_states = {}
            for pin, config in self.pin_configs.items():
                pin_states[pin] = config.state

            return GPIOStatus(
                mode=self.gpio_mode or "Unknown",
                active_pins=active_pins,
                input_pins=input_pins,
                output_pins=output_pins,
                pwm_pins=pwm_pins,
                interrupt_pins=interrupt_pins,
                pin_states=pin_states,
                system_ready=self.initialized,
                last_update=datetime.now()
            )

        except Exception as e:
            self.logger.error(f"Error getting GPIO status: {str(e)}")
            return GPIOStatus(
                mode="Error",
                active_pins=[],
                input_pins=[],
                output_pins=[],
                pwm_pins=[],
                interrupt_pins=[],
                pin_states={},
                system_ready=False,
                last_update=datetime.now()
            )

    async def get_gpio_report(self) -> str:
        """Generate detailed GPIO status report"""
        try:
            status = await self.get_gpio_status()

            report = f"""
{EMOJIS['system']} **GPIO System Status Report**
{EMOJIS['time']} Generated: {format_time(datetime.now())}

{EMOJIS['settings']} **System Information:**
• Mode: `{status.mode}`
• GPIO Library: `{'Available' if self.gpio_available else 'Simulated'}`
• System Ready: `{'Yes' if status.system_ready else 'No'}`
• Total Active Pins: `{len(status.active_pins)}`

{EMOJIS['info']} **Pin Summary:**
• Input Pins: `{len(status.input_pins)}`
• Output Pins: `{len(status.output_pins)}`
• PWM Pins: `{len(status.pwm_pins)}`
• Interrupt Pins: `{len(status.interrupt_pins)}`

{EMOJIS['cpu']} **Active Pins:**"""

            if not status.active_pins:
                report += f"\n• No pins currently configured"
            else:
                for pin in sorted(status.active_pins):
                    config = self.pin_configs.get(pin)
                    if config:
                        state_info = ""
                        if config.mode == 'output':
                            state_info = f"State: {'HIGH' if config.state else 'LOW'}"
                        elif config.mode == 'input':
                            state_info = f"State: {'HIGH' if config.state else 'LOW'}"
                        elif config.mode == 'pwm':
                            state_info = f"Duty: {config.state}%, Freq: {config.frequency}Hz"

                        report += f"\n• Pin {pin} ({config.mode}): {state_info}"
                        if config.description:
                            report += f" - {config.description}"

            report += f"""

{EMOJIS['memory']} **Available Resources:**
• Available GPIO Pins: `{len(self.ALL_GPIO_PINS)}`
• Used Pins: `{len(status.active_pins)}`
• Free Pins: `{len(self.ALL_GPIO_PINS) - len(status.active_pins)}`

{EMOJIS['info']} **Hardware Support:**
• RPi.GPIO: `{'Available' if self.gpio_available else 'Not Available'}`
• gpiozero: `{'Available' if self.gpiozero_available else 'Not Available'}`
• SPI: `{'Available' if self.spi_available else 'Not Available'}`
• I2C: `{'Available' if self.i2c_available else 'Not Available'}`
            """

            return report

        except Exception as e:
            self.logger.error(f"Error generating GPIO report: {str(e)}")
            return f"{EMOJIS['error']} Error generating GPIO report: {str(e)}"

    async def get_pin_info(self) -> str:
        """Get Raspberry Pi 4B pin information"""
        return f"""
{EMOJIS['info']} **Raspberry Pi 4B GPIO Pin Information**

{EMOJIS['cpu']} **Available GPIO Pins:**
• Digital I/O: Pins 2-27 (26 pins total)
• All pins support 3.3V logic levels

{EMOJIS['network']} **Special Function Pins:**
• I2C1: Pin 2 (SDA), Pin 3 (SCL)
• SPI0: Pin 7 (CE1), Pin 8 (CE0), Pin 9 (MISO), Pin 10 (MOSI), Pin 11 (SCLK)
• UART: Pin 14 (TXD), Pin 15 (RXD)
• PWM: Pin 12 (PWM0), Pin 13 (PWM1), Pin 18 (PWM0), Pin 19 (PWM1)

{EMOJIS['power']} **Power Pins:**
• 3.3V: Pins 1, 17
• 5V: Pins 2, 4
• Ground: Pins 6, 9, 14, 20, 25, 30, 34, 39

{EMOJIS['warning']} **Important Notes:**
• Maximum current per pin: 16mA
• Total current for all pins: 50mA
• Voltage: 3.3V (NOT 5V tolerant)
• Always use appropriate resistors for LEDs
• Be careful with pin assignments to avoid conflicts
        """

# Helper function to check if running on Raspberry Pi
def is_raspberry_pi() -> bool:
    """Check if running on Raspberry Pi"""
    try:
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()
            return 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo
    except Exception:
        return False