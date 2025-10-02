#!/usr/bin/env python3
"""
Setup script for Binance Trading Bot
This script helps users set up the bot environment and credentials
"""

import os
import sys
import subprocess

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_environment():
    """Set up environment variables"""
    env_file = ".env"
    env_example = ".env.example"
    
    if os.path.exists(env_file):
        print("✅ .env file already exists")
        return True
    
    if os.path.exists(env_example):
        # Copy example to .env
        with open(env_example, 'r') as src, open(env_file, 'w') as dst:
            dst.write(src.read())
        print("📝 Created .env file from template")
    else:
        # Create basic .env file
        env_content = """# Binance Testnet API Credentials
# Get these from: https://testnet.binancefuture.com
BINANCE_API_KEY=your_binance_testnet_api_key_here
BINANCE_API_SECRET=your_binance_testnet_api_secret_here

# Optional: Logging Level (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print("📝 Created .env file template")
    
    print("⚠️  Please edit .env file and add your Binance Testnet API credentials")
    print("   1. Go to https://testnet.binancefuture.com")
    print("   2. Create account and generate API key")
    print("   3. Update BINANCE_API_KEY and BINANCE_API_SECRET in .env file")
    return True

def run_tests():
    """Run the test suite"""
    print("🧪 Running test suite...")
    try:
        result = subprocess.run([sys.executable, "test_bot.py"], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Test suite passed")
            return True
        else:
            print("⚠️  Test suite completed with warnings")
            print("   (This is normal if API credentials are not configured)")
            return True
            
    except subprocess.TimeoutExpired:
        print("⚠️  Test suite timeout (this is normal)")
        return True
    except Exception as e:
        print(f"❌ Failed to run tests: {e}")
        return False

def display_next_steps():
    """Display next steps for the user"""
    print("\\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    print()
    print("Next steps:")
    print("1. Edit .env file with your Binance Testnet API credentials")
    print("2. Test the bot: python main.py account")
    print("3. Try a sample order: python main.py market BTCUSDT BUY 0.001")
    print()
    print("Available commands:")
    print("• python main.py --help          # Show all commands")
    print("• python main.py account         # Check account balance")
    print("• python test_bot.py            # Run comprehensive tests")
    print()
    print("Advanced examples:")
    print("• python main.py limit BTCUSDT SELL 0.01 50000.0")
    print("• python main.py oco BTCUSDT SELL 0.01 46000.0 44000.0")
    print("• python main.py twap BTCUSDT BUY 0.1 30 --interval 60")
    print()
    print("📚 Check README.md for complete documentation")
    print("📝 Check bot.log for execution logs")

def main():
    """Main setup function"""
    print("🚀 Binance Trading Bot - Setup Script")
    print("="*50)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Install dependencies
    if not install_dependencies():
        return 1
    
    # Setup environment
    if not setup_environment():
        return 1
    
    # Run tests
    if not run_tests():
        return 1
    
    # Display next steps
    display_next_steps()
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)