"""
Run dataset preparation with token as command line argument.
Usage: python run_with_token_arg.py YOUR_TOKEN_HERE
"""
import sys
from huggingface_hub import login
import subprocess
import os

if len(sys.argv) < 2:
    print("Usage: python run_with_token_arg.py YOUR_HF_TOKEN")
    print("\nOr set environment variable:")
    print("  Windows CMD: set HF_TOKEN=your_token")
    print("  Windows PowerShell: $env:HF_TOKEN='your_token'")
    print("  Linux/Mac: export HF_TOKEN='your_token'")
    sys.exit(1)

token = sys.argv[1].strip()

if not token:
    print("❌ Empty token provided.")
    sys.exit(1)

print("🔐 Logging in to Hugging Face...")
try:
    login(token=token)
    print("✓ Successfully logged in!")
except Exception as e:
    print(f"❌ Error logging in: {e}")
    sys.exit(1)

# Set environment variable
os.environ["HF_TOKEN"] = token

print("\n📥 Starting dataset download...")
print("=" * 60)

try:
    result = subprocess.run(["python", "prepare_dataset.py"], check=True)
    print("\n✅ Dataset preparation completed successfully!")
    print(f"📄 CSV file saved to: comments_3000.csv")
except subprocess.CalledProcessError as e:
    print("\n❌ Dataset preparation failed.")
    sys.exit(1)

