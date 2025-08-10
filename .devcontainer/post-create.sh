#!/bin/bash
set -e

echo "🚀 Setting up NSFW Novel Generator development environment..."

# Install Python dependencies
echo "📦 Installing Python dependencies..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

# Set up environment
echo "🔧 Setting up environment..."
cp .env.example .env 2>/dev/null || true

echo "✅ Development environment setup complete!"
echo ""
echo "To get started:"
echo "1. Update your API key in .env file: OPENROUTER_API_KEY=your-key-here"
echo "2. Start the Flask server: python3 app.py"
echo "3. Open http://localhost:5000 in your browser"