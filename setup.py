#!/usr/bin/env python3
"""
Setup script for the Email and Weather Automation Agent.
Handles initial setup, configuration validation, and dependency installation.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version {sys.version.split()[0]} is compatible")

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)

def create_directories():
    """Create necessary directories."""
    directories = ['logs', 'config']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def setup_environment():
    """Set up environment configuration."""
    env_file = Path('.env')
    env_example = Path('config.env.example')
    
    if not env_file.exists():
        if env_example.exists():
            shutil.copy(env_example, env_file)
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env file with your configuration")
        else:
            print("❌ config.env.example not found")
            sys.exit(1)
    else:
        print("✅ .env file already exists")

def validate_configuration():
    """Validate basic configuration."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        required_vars = ['EMAIL_ADDRESS', 'EMAIL_PASSWORD', 'OPENWEATHER_API_KEY']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"⚠️  Missing required environment variables: {', '.join(missing_vars)}")
            print("Please update your .env file with the required configuration")
            return False
        else:
            print("✅ All required environment variables are set")
            return True
            
    except ImportError:
        print("⚠️  python-dotenv not installed, skipping configuration validation")
        return False

def test_imports():
    """Test if all modules can be imported."""
    print("🧪 Testing imports...")
    
    test_modules = [
        'requests',
        'dotenv',
        'smtplib',
        'imaplib',
        'email'
    ]
    
    failed_imports = []
    for module in test_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            failed_imports.append(module)
            print(f"❌ {module}")
    
    if failed_imports:
        print(f"❌ Failed to import: {', '.join(failed_imports)}")
        return False
    else:
        print("✅ All modules imported successfully")
        return True

def main():
    """Main setup function."""
    print("🚀 Setting up Email and Weather Automation Agent...")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Create directories
    create_directories()
    
    # Install dependencies
    install_dependencies()
    
    # Setup environment
    setup_environment()
    
    # Test imports
    if not test_imports():
        print("❌ Setup failed due to import errors")
        sys.exit(1)
    
    # Validate configuration
    config_valid = validate_configuration()
    
    print("=" * 50)
    if config_valid:
        print("🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Review and update your .env file with your credentials")
        print("2. Test the agent: python main.py --get-weather --location 'New York'")
        print("3. Start monitoring: python main.py --monitor")
    else:
        print("⚠️  Setup completed with warnings")
        print("\nNext steps:")
        print("1. Update your .env file with required configuration")
        print("2. Run setup again to validate configuration")
    
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()
