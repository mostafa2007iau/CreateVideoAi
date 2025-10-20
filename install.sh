
#!/bin/bash

# --- Color Definitions ---
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# --- Helper Functions ---
function print_info {
    echo -e "${GREEN}[INFO] $1${NC}"
}

function print_warning {
    echo -e "${YELLOW}[WARNING] $1${NC}"
}

function print_error {
    echo -e "${RED}[ERROR] $1${NC}"
}

function check_command {
    if ! command -v $1 &> /dev/null; then
        print_error "$1 is not installed. Please install it before proceeding."
        exit 1
    fi
}

# --- Installation Script ---
print_info "Starting the installation process for the AI Virtual Try-On application..."

# 1. Check for Prerequisites
print_info "Step 1: Checking for required tools (python3, pip, ffmpeg)..."
check_command python3
check_command pip3
check_command ffmpeg
print_info "All required tools are present."

# 2. Create a Python Virtual Environment
VENV_DIR="venv"
if [ -d "$VENV_DIR" ]; then
    print_warning "A virtual environment directory named '$VENV_DIR' already exists. Reusing it."
else
    print_info "Step 2: Creating a Python virtual environment in './$VENV_DIR'..."
    python3 -m venv $VENV_DIR
    if [ $? -ne 0 ]; then
        print_error "Failed to create the virtual environment. Please check your Python installation."
        exit 1
    fi
    print_info "Virtual environment created successfully."
fi

# 3. Activate the Virtual Environment and Install Dependencies
print_info "Step 3: Activating the virtual environment and installing dependencies from requirements.txt..."
print_warning "This step may take a significant amount of time, as it will download large AI models."

# Activate venv
source $VENV_DIR/bin/activate

# Install packages
pip3 install -r virtual_try_on/backend/requirements.txt
if [ $? -ne 0 ]; then
    print_error "Failed to install Python dependencies. Please check your network connection and the requirements.txt file."
    # Deactivate venv before exiting
    deactivate
    exit 1
fi
print_info "All Python dependencies were installed successfully."

# Deactivate venv after installation is complete
deactivate

# --- Final Instructions ---
print_info "------------------------------------------------------------"
print_info "Installation Complete!"
print_info "To run the application, follow these steps:"
echo ""
echo -e "1. Activate the virtual environment:"
echo -e "   ${YELLOW}source $VENV_DIR/bin/activate${NC}"
echo ""
echo -e "2. Start the Flask server:"
echo -e "   ${YELLOW}python virtual_try_on/backend/app.py${NC}"
echo ""
echo -e "3. Open your browser and check the terminal output."
print_info "The application will automatically find a free port and print the correct address to the console."
echo ""
print_warning "Note: The first time you run the server, it may take several minutes to download and load the AI models."
print_info "------------------------------------------------------------"

exit 0
