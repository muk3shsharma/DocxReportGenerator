#!/bin/bash
# Quick deployment script for Render
# Run this script to prepare your project for Render deployment

echo "🚀 Preparing Word Report Generator for Render Deployment"
echo "========================================================="

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found. Please run this script from the project root directory."
    exit 1
fi

echo "✅ Found app.py - correct directory"

# Check for required files
echo "🔍 Checking required files..."

required_files=("requirements.txt" "render.yaml" "word_template.docx" "static/images/d2o_logo.png")
missing_files=()

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file - MISSING"
        missing_files+=("$file")
    fi
done

if [ ${#missing_files[@]} -gt 0 ]; then
    echo ""
    echo "⚠️  Missing required files. Please ensure these files exist:"
    for file in "${missing_files[@]}"; do
        echo "   - $file"
    done
    echo ""
fi

# Generate secret key
echo ""
echo "🔑 Generating SECRET_KEY for deployment:"
python generate_secret.py | grep "SECRET_KEY=" | head -1

echo ""
echo "📋 Next Steps for Render Deployment:"
echo "1. Commit your code to Git:"
echo "   git add ."
echo "   git commit -m 'Ready for Render deployment'"
echo "   git push origin main"
echo ""
echo "2. Go to Render Dashboard: https://dashboard.render.com/"
echo "3. Create new Web Service from your GitHub repository"
echo "4. Use these settings:"
echo "   - Build Command: pip install -r requirements.txt"
echo "   - Start Command: gunicorn --bind 0.0.0.0:\$PORT --workers 4 --timeout 120 app:app"
echo ""
echo "5. Add environment variables:"
echo "   - SECRET_KEY: (use the generated key above)"
echo "   - FLASK_DEBUG: false"
echo ""
echo "6. Deploy and test!"
echo ""
echo "📚 For detailed instructions, see RENDER_DEPLOYMENT.md"
echo ""
echo "🎉 Your app will be live at: https://your-app-name.onrender.com"
