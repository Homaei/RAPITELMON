# 🔌 MOPA GPIO Control Guide for Raspberry Pi 4B

## Overview

The MOPA (Monitoring, Observation, Protection, and Analysis) system now includes comprehensive GPIO control functionality for Raspberry Pi 4B. This allows you to control all GPIO pins, PWM outputs, and hardware interfaces directly through Telegram commands.

## 🚀 Quick Setup

### 1. Deploy the System
```bash
cd /path/to/MOPA
./deploy.sh
```

### 2. Configure Bot
```bash
sudo nano /opt/mopa-agent/config/settings.py
```
Set your:
- `BOT_TOKEN` (from @BotFather)
- `ADMIN_USER_ID` (from @userinfobot)

### 3. Start the Service
```bash
sudo systemctl start mopa-agent
sudo systemctl enable mopa-agent
```

## 🔌 GPIO Commands Reference

### Basic GPIO Commands

#### `/gpio` - GPIO System Status
Shows comprehensive GPIO system information including:
- Active pins and their modes
- System resources and availability
- Hardware support status

#### `/gpioinfo` - GPIO Pin Information
Displays detailed Raspberry Pi 4B pin layout and specifications:
- Available GPIO pins (2-27)
- Special function pins (I2C, SPI, UART, PWM)
- Power pins and voltage levels
- Current limitations and safety notes

#### `/gpiocleanup` - Reset All GPIO
Safely cleans up and resets all GPIO pins to default state.

### Pin Configuration

#### `/pinmode <pin> <mode> [options]`
Configure GPIO pin modes:

**Modes:**
- `input` - Digital input pin
- `output` - Digital output pin
- `pwm` - PWM (Pulse Width Modulation) output

**Options:**
- `pull=up|down|off` - Internal pull-up/pull-down resistors
- `frequency=<hz>` - PWM frequency (1-25000 Hz)
- `description="text"` - Pin description

**Examples:**
```bash
/pinmode 18 output
/pinmode 12 pwm frequency=1000
/pinmode 22 input pull=up description="Button input"
```

### Digital I/O Operations

#### `/digitalwrite <pin> <state>`
Write digital values to output pins:
- `state`: 0 (LOW) or 1 (HIGH)

**Examples:**
```bash
/digitalwrite 18 1    # Set pin 18 HIGH
/digitalwrite 18 0    # Set pin 18 LOW
```

#### `/digitalread <pin>`
Read digital values from input pins:

**Examples:**
```bash
/digitalread 22       # Read pin 22 state
```

### PWM Control

#### `/pwm <pin> <duty_cycle> [frequency]`
Control PWM (Pulse Width Modulation) output:
- `duty_cycle`: 0-100 (percentage)
- `frequency`: 1-25000 Hz (optional)

**Examples:**
```bash
/pwm 18 50           # 50% duty cycle
/pwm 18 75 2000      # 75% duty cycle at 2000Hz
/pwm 12 25           # 25% duty cycle (dim LED)
```

## 🏗️ Hardware Setup Examples

### LED Control
```bash
# Setup LED on pin 18 (with 220Ω resistor)
/pinmode 18 output
/digitalwrite 18 1    # Turn on
/digitalwrite 18 0    # Turn off

# PWM dimming
/pinmode 18 pwm
/pwm 18 50           # 50% brightness
```

### Button Input
```bash
# Setup button on pin 22 with pull-up
/pinmode 22 input pull=up description="Main button"
/digitalread 22      # Read button state
```

### Servo Motor Control
```bash
# Setup servo on pin 12 (50Hz PWM)
/pinmode 12 pwm frequency=50
/pwm 12 7.5          # Center position (1.5ms pulse)
/pwm 12 5            # 0° position (1ms pulse)
/pwm 12 10           # 180° position (2ms pulse)
```

### Motor Speed Control
```bash
# Setup motor control pin
/pinmode 18 pwm frequency=1000
/pwm 18 0            # Stop
/pwm 18 50           # Half speed
/pwm 18 100          # Full speed
```

## 📋 Raspberry Pi 4B GPIO Reference

### Available Pins
- **Digital I/O**: GPIO 2-27 (26 pins total)
- **3.3V Power**: Pins 1, 17
- **5V Power**: Pins 2, 4
- **Ground**: Pins 6, 9, 14, 20, 25, 30, 34, 39

### Special Function Pins
- **I2C1 (SDA/SCL)**: GPIO 2, 3
- **SPI0**: GPIO 7, 8, 9, 10, 11
- **UART**: GPIO 14, 15
- **PWM**: GPIO 12, 13, 18, 19

### Electrical Specifications
- **Logic Level**: 3.3V (NOT 5V tolerant!)
- **Max Current per Pin**: 16mA
- **Max Total Current**: 50mA
- **Input Voltage Range**: 0-3.3V

## ⚠️ Safety Guidelines

### Hardware Safety
1. **Never exceed 3.3V** - Raspberry Pi GPIO is NOT 5V tolerant
2. **Use current limiting resistors** for LEDs (typically 220-470Ω)
3. **Check total current draw** - max 50mA across all pins
4. **Avoid short circuits** - always double-check connections
5. **Use pull-up/pull-down resistors** for floating inputs

### Software Safety
1. **Always cleanup GPIO** when done (`/gpiocleanup`)
2. **Check pin availability** before use
3. **Avoid conflicting pin assignments**
4. **Monitor system logs** for errors
5. **Use appropriate permission levels**

### Pin Conflicts to Avoid
- Don't use I2C pins (2, 3) for digital I/O if using I2C devices
- Don't use SPI pins (7-11) for digital I/O if using SPI devices
- Don't use UART pins (14, 15) if using serial communication
- Be careful with PWM pins - limited hardware PWM available

## 🔧 Troubleshooting

### Common Issues

#### "Permission denied" errors
```bash
# Add user to gpio group
sudo usermod -a -G gpio pi
# Logout and login again
```

#### "Pin already in use" errors
```bash
# Cleanup all GPIO pins
/gpiocleanup
# Or restart the service
sudo systemctl restart mopa-agent
```

#### PWM not working
```bash
# Check if pin supports hardware PWM
/gpioinfo
# Use pins 12, 13, 18, or 19 for best PWM performance
```

#### GPIO library not found
```bash
# Install RPi.GPIO library
/opt/mopa-agent/venv/bin/pip install RPi.GPIO
```

### Monitoring and Logs
```bash
# Check service status
sudo systemctl status mopa-agent

# View live logs
journalctl -u mopa-agent -f

# View GPIO specific logs
tail -f /opt/mopa-agent/data/logs/gpio.log
```

## 🎯 Example Projects

### Smart LED Strip Control
```bash
# Setup RGB LED strip (common cathode)
/pinmode 16 pwm frequency=1000 description="Red channel"
/pinmode 20 pwm frequency=1000 description="Green channel"
/pinmode 21 pwm frequency=1000 description="Blue channel"

# Set colors
/pwm 16 100  # Red full
/pwm 20 0    # Green off
/pwm 21 0    # Blue off

# Purple color
/pwm 16 80   # Red 80%
/pwm 20 0    # Green off
/pwm 21 100  # Blue full
```

### Temperature-Controlled Fan
```bash
# Setup fan control pin
/pinmode 18 pwm frequency=25000 description="Cooling fan"

# Monitor temperature and adjust fan speed via bot
# (Temperature monitoring is built-in to MOPA)
/temperature  # Check current temp
/pwm 18 50    # 50% fan speed for moderate temp
/pwm 18 100   # Full speed for high temp
```

### Smart Relay Control
```bash
# Setup relay pins (active low relays)
/pinmode 16 output description="Light relay"
/pinmode 20 output description="Fan relay"
/pinmode 21 output description="Pump relay"

# Control devices
/digitalwrite 16 0  # Turn on light (relay activates)
/digitalwrite 20 0  # Turn on fan
/digitalwrite 21 1  # Turn off pump (relay deactivates)
```

## 📚 Integration Examples

### Home Automation
- Control lights, fans, and appliances
- Monitor sensors (temperature, humidity, motion)
- Automated irrigation systems
- Security system integration

### Industrial Monitoring
- Control motors and pumps
- Monitor industrial sensors
- Alarm and notification systems
- Data logging and reporting

### Educational Projects
- Learn electronics and programming
- IoT project development
- Robotics control
- Sensor data collection

## 🔗 Additional Resources

- [Raspberry Pi GPIO Pinout](https://pinout.xyz/)
- [RPi.GPIO Documentation](https://pypi.org/project/RPi.GPIO/)
- [GPIO Zero Documentation](https://gpiozero.readthedocs.io/)
- [Raspberry Pi Foundation GPIO Guide](https://www.raspberrypi.org/documentation/hardware/raspberrypi/gpio/)

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review system logs (`journalctl -u mopa-agent`)
3. Verify hardware connections and specifications
4. Ensure proper bot configuration and permissions

---

**🎉 Enjoy your comprehensive GPIO control system!** Your Raspberry Pi is now a powerful, remotely-controlled IoT device with full GPIO capabilities accessible through Telegram.