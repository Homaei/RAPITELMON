# 🔊 MOPA Buzzer Control Guide

## Overview

The MOPA system now includes comprehensive buzzer control functionality that allows you to control buzzers, alarms, and audio signaling devices through Telegram commands. This is perfect for notifications, alerts, and remote audio feedback.

## 🚀 Quick Setup

### 1. Hardware Connection

**Basic Active Buzzer Setup:**
```
Raspberry Pi Pin 18 (GPIO18) ──── Buzzer (+)
Raspberry Pi Ground (Pin 20)  ──── Buzzer (-)
```

**Passive Buzzer with Transistor (Recommended):**
```
Raspberry Pi Pin 18 ──── 1kΩ Resistor ──── Base (NPN Transistor)
Buzzer (+) ──── 5V Power Supply
Buzzer (-) ──── Collector (NPN Transistor)
Emitter (NPN Transistor) ──── Ground
```

### 2. Software Setup

After deploying MOPA system:

```bash
# Setup buzzer on GPIO pin 18
/buzzersetup 18

# Test buzzer with a short beep
/buzzerbeep

# Test with a predefined pattern
/buzzerpattern notification
```

## 🔊 Buzzer Commands Reference

### Main Buzzer Command

#### `/buzzer` - Buzzer Control Panel
Shows comprehensive buzzer status and available commands:
- Configuration status (pin, active state)
- Available commands and patterns
- Quick usage examples

### Setup and Configuration

#### `/buzzersetup <pin>`
Configure a GPIO pin for buzzer control.

**Examples:**
```bash
/buzzersetup 18          # Setup buzzer on GPIO 18
/buzzersetup 12          # Setup buzzer on GPIO 12
/buzzersetup 22          # Setup buzzer on GPIO 22
```

**Recommended Pins:**
- **Pin 18** (GPIO18) - PWM capable, most common
- **Pin 12** (GPIO12) - Hardware PWM pin
- **Pin 16** (GPIO16) - Good alternative
- **Pin 22** (GPIO22) - Simple digital I/O

### Basic Control

#### `/buzzeron` - Turn Buzzer On
Turn the buzzer on continuously.
```bash
/buzzeron                # Turn buzzer on
```
⚠️ **Warning:** Don't forget to turn it off with `/buzzeroff`

#### `/buzzeroff` - Turn Buzzer Off
Turn the buzzer off.
```bash
/buzzeroff               # Turn buzzer off
```

### Custom Beep Patterns

#### `/buzzerbeep [duration] [count] [interval]`
Create custom beep patterns with precise timing.

**Parameters:**
- `duration` - How long each beep lasts (0.1-5.0 seconds)
- `count` - Number of beeps (1-20)
- `interval` - Time between beeps (0.1-2.0 seconds)

**Examples:**
```bash
/buzzerbeep              # Default: 0.5s beep once
/buzzerbeep 0.2          # Short 0.2s beep
/buzzerbeep 0.5 3        # Three 0.5s beeps
/buzzerbeep 0.3 5 0.1    # Five 0.3s beeps with 0.1s gaps
/buzzerbeep 1.0 2 0.5    # Two 1s beeps with 0.5s gap
```

### Predefined Patterns

#### `/buzzerpattern <pattern>`
Play professionally designed buzzer patterns for different scenarios.

**Available Patterns:**

| Pattern | Description | Use Case |
|---------|-------------|----------|
| `short` | Single short beep (0.1s) | Quick notification |
| `long` | Single long beep (1.0s) | Important alert |
| `double` | Two quick beeps | Confirmation |
| `triple` | Three quick beeps | Warning |
| `rapid` | Five rapid beeps | Urgent attention |
| `sos` | SOS morse code (... --- ...) | Emergency signal |
| `alert` | Three medium beeps with pauses | System alert |
| `notification` | Two pleasant beeps | Friendly notification |

**Examples:**
```bash
/buzzerpattern short          # Quick beep
/buzzerpattern notification   # Pleasant notification sound
/buzzerpattern sos            # Emergency SOS pattern
/buzzerpattern alert          # System alert sound
/buzzerpattern rapid          # Urgent attention getter
```

## 🎯 Usage Examples

### Home Automation Scenarios

#### Door/Window Alerts
```bash
# Setup buzzer for door sensor
/buzzersetup 18

# Door opened notification
/buzzerpattern notification

# Door left open warning
/buzzerpattern alert

# Security breach alarm
/buzzerpattern rapid
```

#### System Notifications
```bash
# Boot complete notification
/buzzerpattern double

# Low battery warning
/buzzerpattern triple

# Critical system error
/buzzerpattern sos
```

#### Timer and Reminder Alerts
```bash
# Cooking timer finished
/buzzerbeep 0.5 10 0.3

# Meeting reminder (5 minutes before)
/buzzerpattern notification

# Deadline warning (1 minute before)
/buzzerpattern alert
```

### Industrial/IoT Applications

#### Equipment Status Signals
```bash
# Machine ready signal
/buzzerpattern double

# Process complete notification
/buzzerbeep 2.0 1

# Error condition alarm
/buzzerpattern rapid

# Maintenance required
/buzzerpattern triple
```

#### Remote Diagnostics
```bash
# System health check OK
/buzzerpattern short

# Warning condition detected
/buzzerpattern alert

# Critical failure detected
/buzzerpattern sos
```

## 🔧 Advanced Usage

### Integration with Other GPIO Functions

You can combine buzzer control with other GPIO operations:

```bash
# Setup LED and buzzer on different pins
/pinmode 16 output description="Status LED"
/buzzersetup 18

# LED + Buzzer notification
/digitalwrite 16 1       # Turn on LED
/buzzerpattern notification
/digitalwrite 16 0       # Turn off LED
```

### Automated Patterns with Monitoring

The buzzer can be triggered automatically by system events:
- High temperature alerts
- Low disk space warnings
- Network connectivity issues
- Security breach detection
- Process failures

### Custom Alert Sequences

Create complex alert sequences:

```bash
# Multi-stage alert sequence
/buzzerpattern notification    # Initial notification
# (wait a moment)
/buzzerpattern alert          # Escalated alert
# (wait longer)
/buzzerpattern sos            # Emergency level
```

## 🛠️ Hardware Setup Guide

### Active Buzzer (Simplest)
**Connection:**
- Buzzer (+) → GPIO Pin (e.g., Pin 18)
- Buzzer (-) → Ground (e.g., Pin 20)

**Characteristics:**
- Built-in oscillator
- Fixed frequency tone
- Simple on/off control
- Current: ~5-10mA
- Voltage: 3.3V compatible

### Passive Buzzer (More Control)
**Connection with Transistor Driver:**
- GPIO Pin → 1kΩ Resistor → Transistor Base
- Buzzer (+) → 5V Supply
- Buzzer (-) → Transistor Collector
- Transistor Emitter → Ground

**Advantages:**
- Higher volume
- Better current handling
- Can drive 5V buzzers
- More reliable

### Piezo Buzzer
**Connection:**
- Piezo (+) → GPIO Pin
- Piezo (-) → Ground
- Optional: Series resistor (100Ω) for current limiting

**Benefits:**
- Very low current consumption
- High frequency response
- Durable and reliable
- No moving parts

## ⚠️ Safety Guidelines

### Electrical Safety
1. **Current Limits:** Raspberry Pi GPIO pins provide max 16mA
2. **Voltage:** Use 3.3V compatible buzzers or proper level shifting
3. **Protection:** Use series resistors (220-470Ω) for current limiting
4. **Transistor Drivers:** Use for high-current or 5V buzzers
5. **Power Supply:** Separate 5V supply for high-power buzzers

### Software Safety
1. **Timing Limits:** Maximum beep duration is 5 seconds
2. **Count Limits:** Maximum 20 beeps per command
3. **Concurrency:** Only one buzzer operation at a time
4. **Auto-Cleanup:** Buzzer automatically turns off after patterns
5. **Permission Control:** Buzzer requires Power User level access

### Acoustic Considerations
1. **Volume:** Consider your environment (neighbors, pets, etc.)
2. **Frequency:** Some buzzers can be very loud or piercing
3. **Duration:** Long continuous buzzing can be annoying
4. **Pattern Design:** Use pleasant patterns for notifications

## 🔍 Troubleshooting

### Common Issues

#### "Buzzer not configured" error
```bash
# Solution: Setup buzzer first
/buzzersetup 18
```

#### No sound from buzzer
1. Check hardware connections
2. Verify GPIO pin number
3. Test with multimeter (should see 3.3V when on)
4. Try different GPIO pin

```bash
# Test buzzer pin directly
/pinmode 18 output
/digitalwrite 18 1      # Should hear buzzer
/digitalwrite 18 0      # Should stop
```

#### Buzzer stuck on
```bash
# Force buzzer off
/buzzeroff

# Or cleanup all GPIO
/gpiocleanup
```

#### Permission denied errors
- Ensure you have Power User level access
- Contact admin to upgrade your permission level

### Hardware Testing

#### Test GPIO Pin Output
```bash
# Test if GPIO pin is working
/pinmode 18 output
/digitalwrite 18 1      # Pin should output 3.3V
/digitalread 18         # Should show 1 (HIGH)
/digitalwrite 18 0      # Pin should output 0V
/digitalread 18         # Should show 0 (LOW)
```

#### Test with LED First
Before connecting buzzer, test with LED:
```bash
# Connect LED with 220Ω resistor to test pin
/pinmode 18 output
/digitalwrite 18 1      # LED should turn on
/digitalwrite 18 0      # LED should turn off
```

### Monitoring and Logs

#### Check System Logs
```bash
# View system logs
sudo journalctl -u mopa-agent -f

# View GPIO specific logs
tail -f /opt/mopa-agent/data/logs/gpio.log

# Check for buzzer-related errors
grep -i buzzer /opt/mopa-agent/data/logs/system.log
```

#### Status Monitoring
```bash
# Check buzzer status anytime
/buzzer

# Check all GPIO status
/gpio

# Check system status
/status
```

## 📚 Integration Examples

### Smart Home Integration

#### Security System
```bash
# Door sensor alert
/buzzerpattern notification

# Motion detected
/buzzerpattern double

# Alarm armed/disarmed
/buzzerpattern triple

# Emergency alert
/buzzerpattern sos
```

#### Appliance Notifications
```bash
# Washer finished
/buzzerbeep 0.5 5 0.3

# Oven preheated
/buzzerpattern double

# Refrigerator door open
/buzzerbeep 0.2 1
```

#### Environmental Monitoring
```bash
# Temperature too high
/buzzerpattern alert

# Humidity warning
/buzzerpattern triple

# Air quality poor
/buzzerbeep 0.3 3 0.5
```

### Industrial Applications

#### Process Control
```bash
# Process started
/buzzerpattern short

# Process completed successfully
/buzzerpattern notification

# Process error
/buzzerpattern alert

# Emergency stop activated
/buzzerpattern sos
```

#### Equipment Monitoring
```bash
# Equipment ready
/buzzerpattern double

# Maintenance due
/buzzerbeep 1.0 3 1.0

# Fault detected
/buzzerpattern rapid
```

## 🎵 Pattern Design Guide

### Creating Effective Audio Patterns

#### Notification Patterns (Gentle)
- Short duration (0.1-0.3s)
- Low count (1-2 beeps)
- Pleasant intervals (0.2-0.5s)
- Use for: confirmations, reminders

#### Warning Patterns (Attention-Getting)
- Medium duration (0.3-0.5s)
- Medium count (3-5 beeps)
- Quick intervals (0.1-0.3s)
- Use for: warnings, alerts

#### Emergency Patterns (Urgent)
- Variable duration patterns
- Higher count (5+ beeps)
- Minimal intervals (0.1s)
- Use for: emergencies, critical alerts

#### Custom Pattern Examples
```bash
# Gentle notification
/buzzerbeep 0.2 2 0.3

# Moderate warning
/buzzerbeep 0.4 3 0.2

# Urgent attention
/buzzerbeep 0.1 7 0.1

# Slow alert
/buzzerbeep 0.8 3 0.8

# Morse code pattern (custom)
/buzzerbeep 0.1 3 0.1    # Three short (S)
/buzzerbeep 0.3 3 0.1    # Three long (O)
/buzzerbeep 0.1 3 0.1    # Three short (S)
```

## 🎯 Best Practices

### Pattern Selection
1. **Match urgency to pattern intensity**
2. **Use consistent patterns for similar events**
3. **Test patterns before deployment**
4. **Consider acoustic environment**
5. **Avoid overuse to prevent habituation**

### System Integration
1. **Combine with LED indicators**
2. **Log buzzer events for debugging**
3. **Use with temperature/sensor monitoring**
4. **Integrate with alert management system**
5. **Provide manual override capability**

### Maintenance
1. **Regularly test buzzer functionality**
2. **Check connections periodically**
3. **Monitor for hardware wear**
4. **Keep backup buzzers available**
5. **Document buzzer configurations**

---

**🔊 Enjoy your comprehensive buzzer control system!** Your Raspberry Pi can now provide rich audio feedback and notifications for any application through simple Telegram commands.