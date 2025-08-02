#!/bin/bash
# Build script for Render deployment

echo "🚀 Starting build process for Word Report Generator..."

# Update pip
echo "📦 Updating pip..."
pip install --upgrade pip

# Install dependencies
echo "📋 Installing Python dependencies..."
pip install -r requirements.txt

# Verify critical files exist
echo "🔍 Verifying required files..."

if [ ! -f "word_template.docx" ]; then
    echo "⚠️  Warning: word_template.docx not found!"
    echo "   Please ensure your Word template is in the repository root."
fi

if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found!"
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p static/uploads
mkdir -p static/images
mkdir -p static/css
mkdir -p static/js
mkdir -p output
mkdir -p templates

echo "✅ Build completed successfully!"
echo "🌐 Ready to deploy on Render!"
