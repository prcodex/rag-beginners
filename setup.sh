#!/bin/bash

# RAG Chunking for Beginners - Setup Script

echo "🚀 RAG Chunking for Beginners - Setup"
echo "======================================"
echo ""

# Check Python version
echo "📌 Checking Python version..."
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Found: $python_version"
else
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "📌 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "📌 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo ""
echo "📌 Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

# Check for OpenAI API key
echo ""
echo "📌 Checking OpenAI API key..."
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  OpenAI API key not found"
    echo ""
    echo "Please set your OpenAI API key:"
    echo "  export OPENAI_API_KEY='your-api-key-here'"
    echo ""
    echo "Get your API key from: https://platform.openai.com/api-keys"
else
    echo "✅ OpenAI API key found"
fi

# Create example directories
echo ""
echo "📌 Creating project structure..."
mkdir -p examples/sample_pdf
mkdir -p docs
mkdir -p lancedb_articles

echo "✅ Setup complete!"
echo ""
echo "🎉 You're ready to start!"
echo ""
echo "Next steps:"
echo "1. Make sure you have set your OpenAI API key (if not already done)"
echo "2. Add a PDF file to test with:"
echo "   cp your-pdf.pdf examples/news_compilation.pdf"
echo "3. Run the example:"
echo "   python examples/basic_usage.py"
echo ""
echo "📚 Check the docs/ folder for learning materials!"
