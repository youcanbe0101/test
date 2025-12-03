#!/bin/bash
# Script to run the automated scheduler

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Default interval is 24 hours
INTERVAL=${1:-24}

echo "Starting AWS re:Invent 2025 Collector Scheduler"
echo "Collection interval: Every $INTERVAL hours"
echo "Press Ctrl+C to stop"
echo ""

# Run the scheduler
python3 scheduler.py --interval $INTERVAL
