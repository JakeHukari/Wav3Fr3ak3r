#!/bin/bash
################################################################################
# Wav3Fr3ak3r - Setup Script for WSL/Linux
# Unified RF Security Testing Platform
################################################################################

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║                   WAV3FR3AK3R - SETUP                       ║"
echo "║           Unified RF Security Testing Platform              ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
VENV_DIR="$BACKEND_DIR/venv"

echo -e "${YELLOW}[*] Project root: $PROJECT_ROOT${NC}"

# Function to print status messages
print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_info() {
    echo -e "${BLUE}[i]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Check if running in WSL
if grep -qi microsoft /proc/version; then
    print_status "Running in WSL"
else
    print_warning "Not running in WSL - this script is optimized for WSL"
fi

# Step 1: Check system dependencies
echo ""
print_info "Checking system dependencies..."

check_command() {
    if command -v $1 &> /dev/null; then
        print_status "$1 is installed"
        return 0
    else
        print_error "$1 is not installed"
        return 1
    fi
}

MISSING_DEPS=false

if ! check_command python3; then MISSING_DEPS=true; fi
if ! check_command pip3; then MISSING_DEPS=true; fi

if [ "$MISSING_DEPS" = true ]; then
    print_error "Missing required dependencies"
    echo ""
    print_info "Install missing dependencies with:"
    echo "  sudo apt update"
    echo "  sudo apt install -y python3 python3-pip python3-venv"
    exit 1
fi

# Check USB libraries
print_info "Checking USB libraries..."
dpkg -l | grep -q libusb-1.0-0-dev || {
    print_warning "libusb development libraries not found"
    echo "  Install with: sudo apt install -y libusb-1.0-0-dev libudev-dev"
}

# Step 2: Create/activate virtual environment
echo ""
print_info "Setting up Python virtual environment..."

if [ ! -d "$VENV_DIR" ]; then
    print_info "Creating virtual environment at $VENV_DIR"
    python3 -m venv "$VENV_DIR"
    print_status "Virtual environment created"
else
    print_status "Virtual environment already exists"
fi

# Activate venv
source "$VENV_DIR/bin/activate"
print_status "Virtual environment activated"

# Step 3: Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip --quiet
print_status "pip upgraded"

# Step 4: Install Python dependencies
echo ""
print_info "Installing Python dependencies..."

cd "$BACKEND_DIR"

if [ -f "requirements.txt" ]; then
    print_info "Installing from requirements.txt..."
    pip install -r requirements.txt --quiet
    print_status "Python dependencies installed"
else
    print_error "requirements.txt not found at $BACKEND_DIR/requirements.txt"
    exit 1
fi

# Step 5: Check for RfCat (optional, Linux-only)
echo ""
print_info "Checking RfCat installation..."

if python3 -c "import rflib" 2>/dev/null; then
    print_status "RfCat is installed"
else
    print_warning "RfCat not found - Yard Stick One will not work"
    print_info "Install RfCat manually:"
    echo "  git clone https://github.com/atlas0fd00m/rfcat.git"
    echo "  cd rfcat && sudo python3 setup.py install"
fi

# Step 6: Check user permissions
echo ""
print_info "Checking user permissions for USB access..."

if groups | grep -q dialout && groups | grep -q plugdev; then
    print_status "User is in dialout and plugdev groups"
else
    print_warning "User not in required groups"
    print_info "Add user to groups with:"
    echo "  sudo usermod -a -G dialout \$USER"
    echo "  sudo usermod -a -G plugdev \$USER"
    echo "  Then logout and login again"
fi

# Step 7: Check udev rules
echo ""
print_info "Checking udev rules..."

if [ -f "/etc/udev/rules.d/99-rf-devices.rules" ]; then
    print_status "udev rules found"
else
    print_warning "udev rules not found"
    print_info "Create udev rules for RF devices (see REBUILD_CHECKLIST.md Phase 1.5)"
fi

# Step 8: USB device check
echo ""
print_info "Checking for USB devices..."

if command -v lsusb &> /dev/null; then
    print_info "Connected USB devices:"
    lsusb | while read line; do
        echo "    $line"
    done

    # Check for known RF devices
    if lsusb | grep -q "1d50:6098"; then
        print_status "Yard Stick One detected!"
    fi

    if lsusb | grep -q "1915:7777"; then
        print_status "Crazy Radio PA detected (runtime mode)!"
    elif lsusb | grep -q "1915:0102"; then
        print_warning "Crazy Radio PA detected (bootloader mode) - needs firmware flash"
    fi

    if lsusb | grep -q "0b95:772b"; then
        print_status "WiFi Pineapple detected!"
    fi
else
    print_warning "lsusb not available - cannot check USB devices"
    echo "  Install with: sudo apt install -y usbutils"
fi

# Step 9: Create convenience scripts
echo ""
print_info "Creating launcher scripts..."

# Create start script
cat > "$PROJECT_ROOT/start-backend.sh" << 'EOF'
#!/bin/bash
# Start Wav3Fr3ak3r backend

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/backend"

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Run ./setup.sh first"
    exit 1
fi

source venv/bin/activate

echo "Starting Wav3Fr3ak3r backend..."
echo "API docs will be available at: http://localhost:8000/docs"
echo "Press Ctrl+C to stop"
echo ""

python main.py
EOF

chmod +x "$PROJECT_ROOT/start-backend.sh"
print_status "Created start-backend.sh"

# Create stop script
cat > "$PROJECT_ROOT/stop-backend.sh" << 'EOF'
#!/bin/bash
# Stop Wav3Fr3ak3r backend

pkill -f "python.*main.py" && echo "Backend stopped" || echo "Backend not running"
EOF

chmod +x "$PROJECT_ROOT/stop-backend.sh"
print_status "Created stop-backend.sh"

# Create status check script
cat > "$PROJECT_ROOT/check-devices.sh" << 'EOF'
#!/bin/bash
# Check RF device status

echo "=== USB Devices ==="
lsusb 2>/dev/null || echo "lsusb not available"

echo ""
echo "=== Serial Devices ==="
ls -la /dev/ttyUSB* 2>/dev/null || echo "No ttyUSB devices found"

echo ""
echo "=== RF Device Detection ==="
if lsusb 2>/dev/null | grep -q "1d50:6098"; then
    echo "✓ Yard Stick One detected"
else
    echo "✗ Yard Stick One not found"
fi

if lsusb 2>/dev/null | grep -q "1915:7777"; then
    echo "✓ Crazy Radio PA detected (runtime mode)"
elif lsusb 2>/dev/null | grep -q "1915:0102"; then
    echo "⚠ Crazy Radio PA in bootloader mode"
else
    echo "✗ Crazy Radio PA not found"
fi

if lsusb 2>/dev/null | grep -q "0b95:772b"; then
    echo "✓ WiFi Pineapple detected"
else
    echo "✗ WiFi Pineapple not found"
fi

echo ""
echo "=== Backend Status ==="
if pgrep -f "python.*main.py" > /dev/null; then
    echo "✓ Backend is running"
    echo "  PID: $(pgrep -f 'python.*main.py')"
else
    echo "✗ Backend is not running"
fi

echo ""
echo "=== Network Check ==="
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ Backend API is responding"
    curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || echo ""
else
    echo "✗ Backend API is not responding"
fi
EOF

chmod +x "$PROJECT_ROOT/check-devices.sh"
print_status "Created check-devices.sh"

# Step 10: Success summary
echo ""
echo -e "${GREEN}"
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                    SETUP COMPLETE!                           ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

print_info "Quick Start Commands:"
echo ""
echo "  Start backend:    ./start-backend.sh"
echo "  Stop backend:     ./stop-backend.sh"
echo "  Check devices:    ./check-devices.sh"
echo ""
print_info "Access the API documentation:"
echo "  http://localhost:8000/docs"
echo ""
print_info "Next steps:"
echo "  1. Ensure USB devices are attached to WSL (use usbipd on Windows)"
echo "  2. Run ./check-devices.sh to verify device detection"
echo "  3. Run ./start-backend.sh to start the backend server"
echo "  4. Start the frontend (see frontend/README.md)"
echo ""

print_info "For detailed instructions, see:"
echo "  - REBUILD_CHECKLIST.md"
echo "  - QUICKSTART.md"
echo "  - docs/REBUILD_GUIDE.md"
echo ""
