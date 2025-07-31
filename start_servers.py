#!/usr/bin/env python3
"""
Start both Flask and Next.js servers for the hybrid business platform
"""
import subprocess
import time
import os
import sys

def start_flask():
    """Start Flask server on port 5000"""
    print("Starting Flask server...")
    return subprocess.Popen([sys.executable, "main.py"], cwd=".")

def start_nextjs():
    """Start Next.js server on port 3000"""
    print("Starting Next.js server...")
    return subprocess.Popen(["npx", "next", "start", "--port=3000"], cwd="my-groq-app")

def main():
    print("🚀 Starting Business Platform with Groq AI Integration")
    print("=" * 60)
    
    # Start Flask backend
    flask_process = start_flask()
    time.sleep(3)
    
    # Start Next.js frontend
    nextjs_process = start_nextjs()
    time.sleep(3)
    
    print("\n✅ Services Started Successfully!")
    print("Flask Backend:  http://localhost:5000")
    print("Next.js Frontend: http://localhost:3000")
    print("AI Chat Interface: http://localhost:3000/chat")
    print("\nPress Ctrl+C to stop all services")
    
    try:
        # Keep running until interrupted
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        flask_process.terminate()
        nextjs_process.terminate()
        print("Services stopped.")

if __name__ == "__main__":
    main()