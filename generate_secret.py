#!/usr/bin/env python3
"""
Generate a secure secret key for Flask application
Run this script to get a random secret key for your .env file
"""

import secrets
import string

def generate_secret_key(length=32):
    """Generate a cryptographically secure secret key"""
    return secrets.token_urlsafe(length)

def generate_password(length=16):
    """Generate a secure password"""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

if __name__ == "__main__":
    print("🔐 Secret Key Generator for Word Report Generator")
    print("=" * 55)
    print()
    
    # Generate secret key
    secret_key = generate_secret_key(32)
    print(f"🔑 SECRET_KEY for .env file:")
    print(f"SECRET_KEY={secret_key}")
    print()
    
    # Generate alternative formats
    print(f"🔑 Alternative SECRET_KEY (longer):")
    print(f"SECRET_KEY={generate_secret_key(64)}")
    print()
    
    print("📋 Instructions:")
    print("1. Copy one of the SECRET_KEY values above")
    print("2. Add it to your .env file locally")
    print("3. Add it as environment variable in Render Dashboard")
    print()
    print("⚠️  Keep this secret key secure and don't share it publicly!")
    print("🔄 Generate a new key for each environment (dev/staging/prod)")
    print()
    
    # Additional security info
    print("🛡️  Security Tips:")
    print("- Use different keys for development and production")
    print("- Store keys in environment variables, never in code")
    print("- Regenerate keys if compromised")
    print("- Use a password manager to store keys securely")
