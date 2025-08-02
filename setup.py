#!/usr/bin/env python3
"""
Setup script for Word Report Generator
This script helps set up the application for first-time use.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def print_header():
    print("=" * 60)
    print("🚀 Word Report Generator - Setup Script")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("📋 Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required. Current version:", sys.version)
        return False
    print(f"✅ Python {sys.version.split()[0]} is compatible")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def setup_directories():
    """Create necessary directories"""
    print("\n📁 Setting up directories...")
    directories = [
        "static/uploads",
        "static/images", 
        "static/css",
        "static/js",
        "output",
        "templates"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created/verified: {directory}")

def setup_environment():
    """Set up environment file"""
    print("\n⚙️  Setting up environment...")
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            shutil.copy(".env.example", ".env")
            print("✅ Created .env from template")
            print("⚠️  Please edit .env file with your configuration")
        else:
            print("❌ .env.example not found")
            return False
    else:
        print("✅ .env file already exists")
    return True

def check_template_file():
    """Check if Word template exists"""
    print("\n📄 Checking for Word template...")
    template_files = ["word_template.docx", "template.docx"]
    
    for template in template_files:
        if os.path.exists(template):
            print(f"✅ Found template: {template}")
            return True
    
    print("⚠️  Word template not found!")
    print("   Please add your Word template file as 'word_template.docx'")
    print("   The template should contain placeholders like {{MAIN_TITLE}}, {{EVENT_DATE}}, etc.")
    return False

def check_logo():
    """Check if logo file exists"""
    print("\n🖼️  Checking for logo...")
    logo_path = "static/images/d2o_logo.png"
    
    if os.path.exists(logo_path):
        print("✅ Logo found")
        return True
    
    print("⚠️  Logo not found!")
    print(f"   Please add your logo as '{logo_path}'")
    print("   Or update the template to use a different logo path")
    return False

def run_tests():
    """Run basic application tests"""
    print("\n🧪 Running basic tests...")
    try:
        # Test import
        import flask
        import docx
        print("✅ Core modules can be imported")
        
        # Test app creation
        from app import app
        with app.test_client() as client:
            response = client.get('/')
            if response.status_code == 200:
                print("✅ Application starts successfully")
                return True
            else:
                print(f"❌ Application returned status code: {response.status_code}")
                return False
                
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def print_next_steps():
    """Print next steps for user"""
    print("\n" + "=" * 60)
    print("🎉 Setup Complete!")
    print("=" * 60)
    print("\n📋 Next Steps:")
    print("1. Edit the .env file with your configuration")
    print("2. Add your Word template as 'word_template.docx'")
    print("3. Add your logo as 'static/images/d2o_logo.png'")
    print("4. Run the application: python app.py")
    print("5. Open http://localhost:5000 in your browser")
    print("\n💡 Tips:")
    print("- Check README.md for detailed documentation")
    print("- Use 'docker-compose up' for Docker deployment")
    print("- Set FLASK_DEBUG=true in .env for development")
    print("\n🆘 Need help? Check the troubleshooting section in README.md")

def main():
    """Main setup function"""
    print_header()
    
    success = True
    
    # Run setup steps
    success &= check_python_version()
    success &= install_dependencies()
    
    setup_directories()
    success &= setup_environment()
    
    # Check optional components
    check_template_file()
    check_logo()
    
    # Run tests
    if success:
        success &= run_tests()
    
    print_next_steps()
    
    if success:
        print("\n✅ Setup completed successfully!")
        return 0
    else:
        print("\n⚠️  Setup completed with warnings. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
