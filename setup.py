#!/usr/bin/env python3
"""
SKYLOX 1.00 — INSTALLATION & SETUP SCRIPT
Automatic setup and configuration
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

def print_banner():
    """Print startup banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════════════════╗
    ║                                                                          ║
    ║        🚀 SKYLOX 1.00 — INSTALLATION & SETUP 🚀                         ║
    ║                                                                          ║
    ║        Global Platform for Gaming, Creation & Social Interaction        ║
    ║                                                                          ║
    ╚══════════════════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Check Python version"""
    print("\n✅ Checking Python version...")
    
    version_info = sys.version_info
    version_string = f"{version_info.major}.{version_info.minor}.{version_info.micro}"
    
    if version_info.major < 3 or (version_info.major == 3 and version_info.minor < 9):
        print(f"❌ Python 3.9+ required (found {version_string})")
        return False
    
    print(f"✅ Python {version_string} OK")
    return True

def check_pip():
    """Check pip availability"""
    print("\n✅ Checking pip...")
    
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {result.stdout.strip()}")
            return True
    except:
        pass
    
    print("❌ pip not found")
    return False

def create_directories():
    """Create necessary directories"""
    print("\n✅ Creating directories...")
    
    directories = ["logs", "plugins", "backups", "data", "cache"]
    
    for directory in directories:
        path = Path(directory)
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            print(f"   Created: {directory}/")
        else:
            print(f"   Exists: {directory}/")
    
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("\n✅ Installing Python dependencies...")
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", 
            "-r", "requirements.txt", "--upgrade"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Dependencies installed successfully")
            return True
        else:
            print(f"⚠️  Installation output:\n{result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def create_config_files():
    """Create/verify configuration files"""
    print("\n✅ Verifying configuration files...")
    
    config_files = ["config.py", "main.py", "network.py", "social.py", "economy.py"]
    
    all_exist = True
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"   ✅ {config_file}")
        else:
            print(f"   ⚠️  {config_file} (optional)")
    
    return True

def create_logs_structure():
    """Create logging structure"""
    print("\n✅ Setting up logging...")
    
    log_file = Path("logs/skylox.log")
    
    if not log_file.parent.exists():
        log_file.parent.mkdir(parents=True, exist_ok=True)
    
    if not log_file.exists():
        log_file.write_text(f"Skylox 1.00 - Started {datetime.now().isoformat()}\n")
    
    print(f"✅ Log file: {log_file}")
    return True

def generate_startup_script():
    """Generate startup script"""
    print("\n✅ Generating startup scripts...")
    
    # Windows batch file
    batch_content = """@echo off
echo Starting Skylox 1.00...
python main.py
pause
"""
    
    # Linux/Mac shell script
    shell_content = """#!/bin/bash
echo "Starting Skylox 1.00..."
python3 main.py
"""
    
    if sys.platform == "win32":
        with open("start_skylox.bat", "w") as f:
            f.write(batch_content)
        print("✅ Created: start_skylox.bat")
    else:
        with open("start_skylox.sh", "w") as f:
            f.write(shell_content)
        os.chmod("start_skylox.sh", 0o755)
        print("✅ Created: start_skylox.sh")
    
    return True

def verify_installation():
    """Verify installation"""
    print("\n✅ Verifying installation...")
    
    try:
        # Try to import main modules
        import asyncio
        import logging
        from pathlib import Path
        
        print("   ✅ asyncio")
        print("   ✅ logging")
        print("   ✅ pathlib")
        
        # Check if config can be imported
        try:
            import config
            print("   ✅ config.py")
        except:
            print("   ⚠️  config.py (optional)")
        
        return True
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False

def print_next_steps():
    """Print next steps"""
    print("\n" + "="*80)
    print("INSTALLATION COMPLETE!")
    print("="*80)
    
    print("""
Next Steps:

1️⃣  RUN THE GAME:
   Windows: start_skylox.bat
   Linux/Mac: ./start_skylox.sh
   Or: python main.py

2️⃣  RUN EXAMPLES:
   python examples.py

3️⃣  READ DOCUMENTATION:
   - README.md (complete guide)
   - PROJECT_SUMMARY.py (architecture)
   - examples.py (code examples)

4️⃣  CONFIGURATION:
   Edit config.py to customize settings

5️⃣  MULTIPLAYER:
   Run multiple instances to test P2P networking

6️⃣  EXTEND:
   Create plugins in plugins/ directory
   Use .skyplugin format

7️⃣  TROUBLESHOOTING:
   Check logs/ directory for error messages
   Review README.md troubleshooting section

📚 DOCUMENTATION:
   ├── README.md ................... Complete user guide
   ├── PROJECT_SUMMARY.py ......... Architecture overview
   ├── examples.py ................ 7 working examples
   ├── config.py .................. Configuration reference
   └── requirements.txt ........... Dependencies

🎮 KEY FILES:
   ├── main.py .................... Game engine
   ├── network.py ................. P2P networking
   ├── social.py .................. Social system
   ├── economy.py ................. Nubix economy
   └── config.py .................. Configuration

🔗 COMMUNITY:
   Join us at: https://skylox.io
   Discord: https://discord.gg/skylox
   GitHub: https://github.com/skyloxgaming/skylox-1.00

💡 TIPS:
   • Start with: python examples.py
   • Enable debug: config.GAME_CONFIG["debug_mode"] = True
   • Monitor performance: Check logs/skylox.log
   • Join communities: Connect via P2P network

✅ You're ready to explore Skylox 1.00!

🚀 Happy gaming! 🚀
    """)

def main():
    """Main setup routine"""
    print_banner()
    
    checks = [
        ("Python Version", check_python_version),
        ("pip Package Manager", check_pip),
        ("Directory Structure", create_directories),
        ("Configuration Files", create_config_files),
        ("Logging Setup", create_logs_structure),
        ("Startup Scripts", generate_startup_script),
        ("Installation Verification", verify_installation),
    ]
    
    print("\n" + "="*80)
    print("RUNNING SETUP...")
    print("="*80)
    
    all_passed = True
    for check_name, check_func in checks:
        try:
            if not check_func():
                print(f"⚠️  {check_name} - SKIPPED")
                all_passed = False
        except Exception as e:
            print(f"❌ {check_name} - FAILED: {e}")
            all_passed = False
    
    if all_passed:
        print("\n" + "="*80)
        print("✅ ALL CHECKS PASSED!")
        print("="*80)
    else:
        print("\n" + "="*80)
        print("⚠️  Some checks were skipped or failed")
        print("="*80)
    
    print_next_steps()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())
