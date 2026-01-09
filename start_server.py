#!/usr/bin/env python3
"""Start MIDE web server with error handling."""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("=" * 50)
    print("Starting MIDE Web Server...")
    print("=" * 50)
    
    # Check imports
    print("\n[1/4] Checking imports...")
    from web.app import app
    from mide.config import Config
    print("✅ All imports successful")
    
    # Check configuration
    print("\n[2/4] Checking configuration...")
    is_valid, error = Config.validate_api_keys()
    if not is_valid:
        print(f"⚠️  Warning: {error}")
        print("   Server will start but API calls may fail.")
    else:
        print("✅ API keys configured")
    
    # Check Flask app
    print("\n[3/4] Initializing Flask app...")
    print(f"✅ Flask app ready")
    print(f"   Host: {Config.WEB_HOST}")
    print(f"   Port: {Config.WEB_PORT}")
    
    # Start server
    print("\n[4/4] Starting server...")
    print("=" * 50)
    print(f"🌐 Server starting at http://{Config.WEB_HOST}:{Config.WEB_PORT}")
    print("=" * 50)
    
    # Check if running on Railway
    if os.getenv("RAILWAY_ENVIRONMENT"):
        print("🚂 Running on Railway")
        print(f"   Public URL will be provided by Railway")
    else:
        print("\nPress Ctrl+C to stop the server\n")
    
    app.run(
        host=Config.WEB_HOST,
        port=Config.WEB_PORT,
        debug=Config.DEBUG and not os.getenv("RAILWAY_ENVIRONMENT"),  # Disable debug on Railway
        use_reloader=False  # Disable reloader to avoid issues
    )
    
except KeyboardInterrupt:
    print("\n\nServer stopped by user.")
    sys.exit(0)
except Exception as e:
    print(f"\n❌ Error starting server: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

