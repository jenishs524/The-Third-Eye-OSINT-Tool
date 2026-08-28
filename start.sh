#!/bin/bash

# The Third Eye OSINT Startup Script

set -e

echo "🚀 The Third Eye OSINT - Unified OSINT Platform"
echo "=========================================="

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment if needed
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
if [ ! -f ".installed" ]; then
    echo "📥 Installing dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    touch .installed
fi

# Initialize database
if [ ! -f "third_eye_osint.db" ]; then
    echo "🗄️  Initializing database..."
    python cli.py init-db
fi

# Create required directories
mkdir -p data logs reports uploads .cache

# Start application
echo "🎯 Starting The Third Eye OSINT on http://localhost:5000"
echo "📝 Press Ctrl+C to stop"
echo ""

python app.py
