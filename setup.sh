#!/bin/bash
# GreenCompute Project Setup Script
# Automates environment setup and dependency installation

set -e

echo "======================================"
echo "🌿 GreenCompute AI Orchestrator"
echo "Environment Setup Script"
echo "======================================"
echo ""

# Step 1: Create virtual environment
echo "📦 Creating Python virtual environment..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Step 2: Activate virtual environment
echo "🔌 Activating virtual environment..."
source .venv/bin/activate
echo "✅ Virtual environment activated"

# Step 3: Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip
echo "✅ pip upgraded"

# Step 4: Install dependencies
echo "📦 Installing project dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"

# Step 5: Setup environment variables
echo "⚙️  Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ .env file created (please fill in API keys)"
else
    echo "✅ .env file already exists"
fi

# Step 6: Run tests (optional)
echo ""
echo "🧪 Running unit tests..."
python tests/test_calculations.py
echo "✅ Tests passed!"

echo ""
echo "======================================"
echo "✅ Setup Complete!"
echo "======================================"
echo ""
echo "🚀 To start the dashboard, run:"
echo "   streamlit run app.py"
echo ""
echo "📚 Documentation: Check README.md"
echo "🔧 API Reference: Check docs/API.md"
echo ""
