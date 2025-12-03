#!/bin/bash
# Quick script to run AWS re:Invent 2025 updates collection

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the collector
python3 reinvent_collector.py --format both

# View the results
echo ""
echo "Collection complete! Viewing latest results..."
echo ""
python3 reinvent_collector.py --view
