#!/bin/bash

# Default values
TARGETS_FILE="targets.txt"
RATE="10/s"
DURATION="10s"
OUTPUT_FILE=""

# Function to display usage
usage() {
    echo "Usage: $0 [-r RATE] [-d DURATION] [-t TARGETS_FILE] [-o OUTPUT_FILE]"
    echo "  -r RATE          Attack rate (default: 10/s)"
    echo "  -d DURATION      Attack duration (default: 10s)"
    echo "  -t TARGETS_FILE  Path to targets file (default: targets.txt)"
    echo "  -o OUTPUT_FILE   Save binary results to file (optional)"
    echo "  -h               Show this help message"
    exit 1
}

# Parse command line arguments
while getopts "r:d:t:o:h" opt; do
    case $opt in
        r) RATE="$OPTARG" ;;
        d) DURATION="$OPTARG" ;;
        t) TARGETS_FILE="$OPTARG" ;;
        o) OUTPUT_FILE="$OPTARG" ;;
        h) usage ;;
        *) usage ;;
    esac
done

# Check if vegeta is installed
if ! command -v vegeta &> /dev/null; then
    echo "Error: vegeta is not installed. Please install it first."
    echo "Installation: brew install vegeta (macOS) or download from https://github.com/tsenart/vegeta"
    exit 1
fi

# Check if targets file exists
if [[ ! -f "$TARGETS_FILE" ]]; then
    echo "Error: Targets file '$TARGETS_FILE' not found."
    exit 1
fi

echo "Running Vegeta load test with:"
echo "  Rate: $RATE"
echo "  Duration: $DURATION"
echo "  Targets: $TARGETS_FILE"
if [[ -n "$OUTPUT_FILE" ]]; then
    echo "  Output: $OUTPUT_FILE"
fi
echo "----------------------------------------"

# Run the attack
if [[ -n "$OUTPUT_FILE" ]]; then
    # Save results to file and display report
    vegeta attack -rate="$RATE" -duration="$DURATION" -targets="$TARGETS_FILE" > "$OUTPUT_FILE"
    vegeta report "$OUTPUT_FILE"
else
    # Run attack and pipe directly to report
    vegeta attack -rate="$RATE" -duration="$DURATION" -targets="$TARGETS_FILE" | vegeta report
fi
