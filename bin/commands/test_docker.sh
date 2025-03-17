#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check for required tools
for cmd in docker hadolint trivy; do
    if ! command_exists "$cmd"; then
        echo -e "${RED}Error: $cmd is not installed${NC}"
        exit 1
    fi
done

# Function to run tests
run_tests() {
    local image_name=$1
    local dockerfile=$2
    
    echo -e "\n${GREEN}Testing $image_name${NC}"
    
    # Build the image
    echo "Building image..."
    if ! docker build -t "$image_name" -f "$dockerfile" .; then
        echo -e "${RED}Build failed${NC}"
        return 1
    fi
    
    # Run Hadolint
    echo "Running Hadolint..."
    if ! hadolint "$dockerfile"; then
        echo -e "${RED}Hadolint check failed${NC}"
        return 1
    fi
    
    # Run Trivy security scan
    echo "Running Trivy security scan..."
    if ! trivy image "$image_name"; then
        echo -e "${RED}Trivy security scan failed${NC}"
        return 1
    fi
    
    # Run container health check
    echo "Running container health check..."
    container_id=$(docker run -d "$image_name")
    sleep 5
    if ! docker inspect --format='{{.State.Health.Status}}' "$container_id" | grep -q "healthy"; then
        echo -e "${RED}Container health check failed${NC}"
        docker rm -f "$container_id"
        return 1
    fi
    docker rm -f "$container_id"
    
    echo -e "${GREEN}All tests passed for $image_name${NC}"
    return 0
}

# Run tests for both production and test images
run_tests "prodxcloud-backend-prod" "Dockerfile.prod"
run_tests "prodxcloud-backend-test" "Dockerfile.test" 