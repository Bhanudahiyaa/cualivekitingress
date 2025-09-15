#!/bin/bash
# Setup Kasm RTC System
# This script sets up the complete Kasm RTC system for LiveKit-based navigation

set -e

echo "🚀 Setting up Kasm RTC System"
echo "================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is running
check_docker() {
    print_status "Checking Docker..."
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    print_success "Docker is running"
}

# Check if required files exist
check_files() {
    print_status "Checking required files..."
    
    required_files=(
        "kasm_rtc_publisher.py"
        "kasm_rtc_controller.py"
        "kasm_rtc_demo.py"
        "kasm_rtc_setup.py"
    )
    
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            print_error "Required file missing: $file"
            exit 1
        fi
    done
    
    print_success "All required files found"
}

# Install Python dependencies
install_dependencies() {
    print_status "Installing Python dependencies..."
    
    # Check if virtual environment exists
    if [ ! -d "livekit_env" ]; then
        print_status "Creating virtual environment..."
        python3 -m venv livekit_env
    fi
    
    # Activate virtual environment
    source livekit_env/bin/activate
    
    # Install dependencies
    pip install --upgrade pip
    pip install livekit opencv-python loguru numpy
    
    print_success "Dependencies installed"
}

# Start required services
start_services() {
    print_status "Starting required services..."
    
    # Check if .env exists
    if [ ! -f ".env" ]; then
        print_warning "No .env file found, creating default..."
        cat > .env << EOF
ENGINE=docker
LIVEKIT_WS=ws://192.168.1.7:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret
LIVEKIT_PORT=7880
REDIS_HOST=192.168.1.7
REDIS_PORT=6379
RTMP_BASE=rtmp://192.168.1.7:1935
EOF
    fi
    
    # Start LiveKit server
    print_status "Starting LiveKit server..."
    ./scripts/up_livekit.sh
    
    # Start Redis
    print_status "Starting Redis..."
    ./scripts/up_redis.sh
    
    # Start Kasm container
    print_status "Starting Kasm container..."
    ./scripts/up_cua.sh
    
    # Wait for services to be ready
    print_status "Waiting for services to be ready..."
    sleep 10
    
    print_success "Services started"
}

# Setup Kasm container for RTC
setup_kasm_container() {
    print_status "Setting up Kasm container for RTC..."
    
    # Copy RTC publisher to container
    docker cp kasm_rtc_publisher.py cua:/tmp/
    
    # Install dependencies in container
    docker exec cua pip3 install livekit opencv-python loguru numpy
    
    # Install xdotool for input simulation
    docker exec cua apt-get update
    docker exec cua apt-get install -y xdotool
    
    print_success "Kasm container setup completed"
}

# Start RTC publisher in container
start_publisher() {
    print_status "Starting RTC publisher in Kasm container..."
    
    # Start publisher in background
    docker exec -d cua python3 /tmp/kasm_rtc_publisher.py
    
    # Wait for publisher to connect
    sleep 5
    
    print_success "RTC publisher started"
}

# Run health check
run_health_check() {
    print_status "Running health check..."
    
    # Activate virtual environment
    source livekit_env/bin/activate
    
    # Run health check
    python3 kasm_rtc_setup.py --action health
    
    if [ $? -eq 0 ]; then
        print_success "Health check passed"
    else
        print_error "Health check failed"
        exit 1
    fi
}

# Main setup function
main() {
    echo "Starting Kasm RTC setup..."
    echo
    
    check_docker
    check_files
    install_dependencies
    start_services
    setup_kasm_container
    start_publisher
    run_health_check
    
    echo
    print_success "🎉 Kasm RTC system setup completed successfully!"
    echo
    echo "Next steps:"
    echo "1. Run the demo: python3 kasm_rtc_demo.py"
    echo "2. Run interactive mode: python3 kasm_rtc_demo.py --mode interactive"
    echo "3. Check status: python3 kasm_rtc_setup.py --action status"
    echo
    echo "The system is now ready for RTC-based navigation!"
}

# Run main function
main "$@"
