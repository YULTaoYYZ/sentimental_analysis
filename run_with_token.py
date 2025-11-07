"""
Helper script to run dataset preparation with token.
Usage: python run_with_token.py
"""
import os
import subprocess
from huggingface_hub import login

print("=" * 60)
print("Hugging Face Dataset Download")
print("=" * 60)
print()

# Check for token in environment
token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_TOKEN")

if not token:
    print("No token found in environment variables.")
    print("Please enter your Hugging Face token.")
    print("Get it from: https://huggingface.co/settings/tokens")
    print()
    token = input("Enter your token: ").strip()
    
    if not token:
        print("❌ No token provided. Exiting.")
        exit(1)

# Login with the token
try:
    print("\n🔐 Logging in to Hugging Face...")
    login(token=token)
    print("✓ Successfully logged in!")
except Exception as e:
    print(f"❌ Error logging in: {e}")
    exit(1)

# Set environment variable for the script
os.environ["HF_TOKEN"] = token

# Run the dataset preparation script
print("\n📥 Starting dataset download...")
print("=" * 60)
print()

try:
    result = subprocess.run(["python", "prepare_dataset.py"], check=True)
    print("\n" + "=" * 60)
    print("✅ Dataset preparation completed successfully!")
    print("=" * 60)
except subprocess.CalledProcessError as e:
    print("\n" + "=" * 60)
    print("❌ Dataset preparation failed.")
    print("=" * 60)
    exit(1)

