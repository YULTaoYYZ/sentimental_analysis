"""
Update Hugging Face cached token.
Run this to update your token in the cache.
"""
from huggingface_hub import login, HfFolder
import os

print("=" * 60)
print("Update Hugging Face Token")
print("=" * 60)
print()

# Check if token is in environment
env_token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_TOKEN")

if env_token:
    print(f"✓ Found token in environment (length: {len(env_token)})")
    print("Using environment token to login...")
    try:
        login(token=env_token)
        print("✓ Successfully logged in with environment token!")
        print("\nYou can now run: python prepare_dataset.py")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nPlease check your token and try again.")
else:
    print("No token found in environment variables.")
    print("Please enter your new Hugging Face token.")
    print("Get it from: https://huggingface.co/settings/tokens")
    print()
    
    token = input("Enter your token: ").strip()
    
    if not token:
        print("❌ No token provided. Exiting.")
        exit(1)
    
    try:
        print("\n🔐 Logging in...")
        login(token=token)
        print("✓ Successfully logged in!")
        print("\nToken has been saved. You can now run: python prepare_dataset.py")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nPlease check your token and try again.")

