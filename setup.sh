#!/bin/bash
# Setup script for Enhanced Text-to-SQL System

echo "🚀 Setting up Enhanced Text-to-SQL System..."
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "❌ Python 3 not found. Please install Python 3.8+"; exit 1; }
echo "✅ Python found"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
echo "✅ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip
echo "✅ Pip upgraded"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements_enhanced.txt
echo "✅ Dependencies installed"
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p databases uploads cache
echo "✅ Directories created"
echo ""

# Setup databases
echo "Setting up databases..."
cd databases
python setup_databases.py
cd ..
echo "✅ Databases created"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating template..."
    echo "GOOGLE_API_KEY=your_api_key_here" > .env
    echo "📝 Please edit .env and add your Google Gemini API key"
    echo "   Get your key from: https://makersuite.google.com/app/apikey"
else
    echo "✅ .env file exists"
fi
echo ""

echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Make sure your .env file has a valid GOOGLE_API_KEY"
echo "  3. Run: streamlit run app_enhanced.py"
echo ""
echo "Happy querying! 🎉"
