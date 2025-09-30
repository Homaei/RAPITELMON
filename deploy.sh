#!/bin/bash

# MOPA - Raspberry Pi GPIO Monitoring Agent Deployment Script
# Author: Hubert Homaei
# Description: Automated deployment script for Raspberry Pi 4B with full GPIO control

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
INSTALL_DIR="/opt/mopa-agent"
SERVICE_NAME="mopa-agent"
USER="pi"
PYTHON_MIN_VERSION="3.8"

# Print banner
print_banner() {
    echo -e "${BLUE}"
    echo "=========================================================="
    echo "MOPA - Raspberry Pi GPIO Monitoring Agent"
    echo "Advanced Telegram-controlled GPIO monitoring system"
    echo "=========================================================="
    echo -e "${NC}"
}

# Print colored output
print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check if running as root
check_root() {
    if [[ $EUID -eq 0 ]]; then
        print_error "This script should not be run as root"
        print_info "Please run as a regular user (e.g., pi)"
        exit 1
    fi
}

# Check if running on Raspberry Pi
check_raspberry_pi() {
    if ! grep -q "Raspberry Pi\|BCM" /proc/cpuinfo 2>/dev/null; then
        print_warning "Not running on Raspberry Pi - GPIO functionality will be limited"
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_success "Raspberry Pi detected"
    fi
}

# Check Python version
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed"
        exit 1
    fi

    PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    print_info "Python version: $PYTHON_VERSION"

    if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
        print_error "Python 3.8 or higher is required"
        exit 1
    fi
}

# Install system dependencies
install_dependencies() {
    print_info "Installing system dependencies..."

    # Update package list
    sudo apt-get update -qq

    # Install required packages
    sudo apt-get install -y \
        python3-dev \
        python3-pip \
        python3-venv \
        smartmontools \
        lm-sensors \
        i2c-tools \
        gpio \
        git \
        curl \
        systemd

    # Enable GPIO and I2C interfaces
    print_info "Enabling GPIO and I2C interfaces..."

    # Check if interfaces are already enabled
    if ! grep -q "^dtparam=i2c_arm=on" /boot/config.txt; then
        echo "dtparam=i2c_arm=on" | sudo tee -a /boot/config.txt
    fi

    if ! grep -q "^dtparam=spi=on" /boot/config.txt; then
        echo "dtparam=spi=on" | sudo tee -a /boot/config.txt
    fi

    # Add user to required groups
    sudo usermod -a -G i2c,spi,gpio,adm,systemd-journal $USER

    print_success "System dependencies installed"
}

# Setup installation directory
setup_directory() {
    print_info "Setting up installation directory..."

    if [ -d "$INSTALL_DIR" ]; then
        print_warning "Installation directory already exists"
        read -p "Remove existing installation? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            sudo rm -rf "$INSTALL_DIR"
        else
            print_error "Installation cancelled"
            exit 1
        fi
    fi

    sudo mkdir -p "$INSTALL_DIR"
    sudo chown $USER:$USER "$INSTALL_DIR"

    print_success "Installation directory created: $INSTALL_DIR"
}

# Copy application files
copy_files() {
    print_info "Copying application files..."

    # Copy all files to installation directory
    cp -r . "$INSTALL_DIR"

    # Remove unnecessary files
    rm -f "$INSTALL_DIR"/.git* 2>/dev/null || true
    rm -f "$INSTALL_DIR"/deploy.sh 2>/dev/null || true

    # Set permissions
    chmod +x "$INSTALL_DIR/main.py"

    print_success "Application files copied"
}

# Setup Python environment
setup_python_env() {
    print_info "Setting up Python virtual environment..."

    cd "$INSTALL_DIR"

    # Create virtual environment
    python3 -m venv venv

    # Activate virtual environment and install dependencies
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt

    # Install GPIO libraries for Raspberry Pi
    if grep -q "Raspberry Pi\|BCM" /proc/cpuinfo 2>/dev/null; then
        pip install RPi.GPIO gpiozero spidev smbus-cffi
        print_success "Raspberry Pi GPIO libraries installed"
    fi

    deactivate

    print_success "Python environment configured"
}

# Configure bot settings
configure_bot() {
    print_info "Configuring bot settings..."

    cd "$INSTALL_DIR"

    # Check if config already exists
    if [ -f "config/settings.py" ] && grep -q "YOUR_BOT_TOKEN_HERE" "config/settings.py"; then
        print_warning "Bot configuration needed"
        echo "Please configure your bot token and admin user ID:"
        echo "1. Create a bot with @BotFather on Telegram"
        echo "2. Get your user ID from @userinfobot"
        echo "3. Edit $INSTALL_DIR/config/settings.py"
        echo "   - Set BOT_TOKEN to your bot token"
        echo "   - Set ADMIN_USER_ID to your user ID"
    fi

    print_success "Bot configuration prepared"
}

# Create systemd service
create_service() {
    print_info "Creating systemd service..."

    sudo tee /etc/systemd/system/${SERVICE_NAME}.service > /dev/null << EOF
[Unit]
Description=MOPA - Raspberry Pi GPIO Monitoring Agent
After=network.target
Wants=network.target

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/venv/bin
ExecStart=$INSTALL_DIR/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=mopa-agent

# Security settings
NoNewPrivileges=yes
PrivateTmp=yes
ProtectHome=yes
ProtectSystem=strict
ReadWritePaths=$INSTALL_DIR/data

[Install]
WantedBy=multi-user.target
EOF

    # Reload systemd and enable service
    sudo systemctl daemon-reload
    sudo systemctl enable ${SERVICE_NAME}

    print_success "Systemd service created and enabled"
}

# Setup log rotation
setup_logrotate() {
    print_info "Setting up log rotation..."

    sudo tee /etc/logrotate.d/mopa-agent > /dev/null << EOF
$INSTALL_DIR/data/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 $USER $USER
    postrotate
        systemctl reload $SERVICE_NAME 2>/dev/null || true
    endscript
}
EOF

    print_success "Log rotation configured"
}

# Test installation
test_installation() {
    print_info "Testing installation..."

    cd "$INSTALL_DIR"

    # Test Python imports
    if source venv/bin/activate && python3 -c "
import sys
sys.path.insert(0, '.')
from modules.gpio_monitor import GPIOMonitor
from modules.system_monitor import SystemMonitor
print('✅ All modules imported successfully')
"; then
        print_success "Module imports test passed"
    else
        print_error "Module imports test failed"
        return 1
    fi

    # Test GPIO availability
    if source venv/bin/activate && python3 -c "
import sys
sys.path.insert(0, '.')
from modules.gpio_monitor import GPIOMonitor
monitor = GPIOMonitor()
print('✅ GPIO monitor created successfully')
print(f'GPIO Available: {monitor.gpio_available}')
"; then
        print_success "GPIO test passed"
    else
        print_warning "GPIO test failed - this is normal on non-Pi systems"
    fi
}

# Generate deployment report
generate_report() {
    print_info "Generating deployment report..."

    cat > "$INSTALL_DIR/DEPLOYMENT_INFO.md" << EOF
# MOPA Agent Deployment Information

## Installation Details
- **Installation Date**: $(date)
- **Installation Directory**: $INSTALL_DIR
- **Service Name**: $SERVICE_NAME
- **Python Version**: $(python3 --version)
- **System**: $(uname -a)

## Configuration Files
- **Main Config**: $INSTALL_DIR/config/settings.py
- **Service File**: /etc/systemd/system/${SERVICE_NAME}.service
- **Log Directory**: $INSTALL_DIR/data/logs/

## Service Management Commands
\`\`\`bash
# Start the service
sudo systemctl start $SERVICE_NAME

# Stop the service
sudo systemctl stop $SERVICE_NAME

# Restart the service
sudo systemctl restart $SERVICE_NAME

# Check service status
sudo systemctl status $SERVICE_NAME

# View logs
journalctl -u $SERVICE_NAME -f

# View application logs
tail -f $INSTALL_DIR/data/logs/system.log
\`\`\`

## GPIO Commands Available via Telegram
- **/gpio** - Show GPIO system status
- **/pinmode <pin> <mode>** - Configure pin mode (input/output/pwm)
- **/digitalwrite <pin> <state>** - Write to output pin (0/1)
- **/digitalread <pin>** - Read from input pin
- **/pwm <pin> <duty_cycle> [frequency]** - Control PWM output
- **/gpioinfo** - Show GPIO pin information
- **/gpiocleanup** - Reset all GPIO pins

## Available GPIO Pins (Raspberry Pi 4B)
- **Digital I/O**: Pins 2-27 (26 pins total)
- **PWM**: Pins 12, 13, 18, 19
- **I2C**: Pins 2 (SDA), 3 (SCL)
- **SPI**: Pins 7-11
- **UART**: Pins 14, 15

## Important Notes
- Maximum current per pin: 16mA
- Total current for all pins: 50mA
- Voltage: 3.3V (NOT 5V tolerant)
- Always use appropriate resistors for LEDs
- Be careful with pin assignments to avoid conflicts

## Configuration Required
1. Edit $INSTALL_DIR/config/settings.py
2. Set BOT_TOKEN (from @BotFather)
3. Set ADMIN_USER_ID (from @userinfobot)
4. Start the service: sudo systemctl start $SERVICE_NAME

## Troubleshooting
- Check logs: journalctl -u $SERVICE_NAME
- Test config: $INSTALL_DIR/venv/bin/python $INSTALL_DIR/main.py
- GPIO issues: Check user groups and permissions
EOF

    print_success "Deployment report generated: $INSTALL_DIR/DEPLOYMENT_INFO.md"
}

# Main deployment function
main() {
    print_banner

    print_info "Starting MOPA Agent deployment..."

    check_root
    check_raspberry_pi
    check_python
    install_dependencies
    setup_directory
    copy_files
    setup_python_env
    configure_bot
    create_service
    setup_logrotate
    test_installation
    generate_report

    print_success "Deployment completed successfully!"
    echo
    print_info "Next steps:"
    echo "1. Configure bot settings: sudo nano $INSTALL_DIR/config/settings.py"
    echo "2. Start the service: sudo systemctl start $SERVICE_NAME"
    echo "3. Check status: sudo systemctl status $SERVICE_NAME"
    echo "4. View logs: journalctl -u $SERVICE_NAME -f"
    echo
    print_info "For GPIO functionality, you may need to reboot to enable interfaces."
    print_info "Read the deployment report: $INSTALL_DIR/DEPLOYMENT_INFO.md"
}

# Run main function
main "$@"