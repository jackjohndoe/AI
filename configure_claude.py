#!/usr/bin/env python3
"""Helper script to configure Claude API key."""

import os
import sys

def configure_claude():
    """Configure MIDE to use Claude."""
    print("=" * 50)
    print("MIDE Claude Configuration")
    print("=" * 50)
    
    # Get API key from user
    print("\nEnter your Anthropic API key (starts with sk-ant-...):")
    api_key = input("API Key: ").strip()
    
    if not api_key:
        print("❌ No API key provided!")
        return
    
    if not api_key.startswith("sk-ant-"):
        print("⚠️  Warning: API key should start with 'sk-ant-'")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return
    
    # Choose model
    print("\nChoose Claude model:")
    print("1. claude-3-haiku (Fastest, cheapest - Recommended)")
    print("2. claude-3-sonnet (Balanced)")
    print("3. claude-3-opus (Most capable)")
    
    choice = input("Enter choice (1-3, default 1): ").strip() or "1"
    
    model_map = {
        "1": "claude-3-haiku",
        "2": "claude-3-sonnet",
        "3": "claude-3-opus"
    }
    
    model = model_map.get(choice, "claude-3-haiku")
    
    # Create .env content
    env_content = f"""ANTHROPIC_API_KEY={api_key}
MIDE_PROVIDER=anthropic
MIDE_MODEL={model}
MIDE_TEMPERATURE=0.7
MIDE_MAX_TOKENS=2000
"""
    
    # Write .env file
    env_path = ".env"
    try:
        with open(env_path, 'w') as f:
            f.write(env_content)
        print(f"\n✅ Configuration saved to {env_path}")
        print(f"\nSettings:")
        print(f"  Provider: Anthropic")
        print(f"  Model: {model}")
        print(f"  API Key: {api_key[:10]}...")
        print(f"\n🚀 Restart your server to use Claude!")
    except Exception as e:
        print(f"❌ Error writing .env file: {e}")

if __name__ == "__main__":
    configure_claude()


