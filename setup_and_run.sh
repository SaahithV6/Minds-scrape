#!/bin/bash

set -e

echo "Setting up Reddit tracker environment..."

# Install python3-venv if not present
sudo apt-get update -qq
sudo apt-get install -y python3-venv python3-pip

# Create virtual environment
python3 -m venv venv

# Activate venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install praw

# Copy tracker script to working directory if not already here
if [ ! -f "reddit_tracker.py" ]; then
    echo "reddit_tracker.py not found in current directory."
    echo "Please place reddit_tracker.py in the same directory as this script and re-run."
    deactivate
    exit 1
fi

echo ""
echo "Setup complete. Running tracker..."
echo "--------------------------------------"

# Run the tracker
python reddit_tracker.py
