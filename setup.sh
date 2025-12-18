#!/bin/bash
# Quick setup script for BAM Scraper

echo "🚀 Setting up BAM Scraper..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install package
echo "⚙️  Installing BAM Scraper..."
pip install -e .

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium

echo ""
echo "✅ Setup complete!"
echo ""
echo "To use the scraper:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Run examples: python examples/basic_usage.py"
echo "  3. Use in your code: from bam_scraper import Scraper"
echo ""
echo "📚 See README.md for full documentation"
