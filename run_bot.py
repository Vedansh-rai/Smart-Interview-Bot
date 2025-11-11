#!/usr/bin/env python3
"""
Load environment variables from .env file and run smart_bot
"""

import os
import sys

# Load .env file
env_file = '.env'
if os.path.exists(env_file):
    print("Loading environment variables from .env...")
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value
    print("✅ Environment loaded!\n")
else:
    print("⚠️  .env file not found. Web scraping may not work.")
    print("   But existing questions will still work!\n")

# Now import and run the bot
from smart_bot import SmartInterviewBot

def main():
    bot = SmartInterviewBot()
    bot.run()

if __name__ == "__main__":
    main()
