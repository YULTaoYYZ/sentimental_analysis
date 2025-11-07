"""
Quick script to login to Hugging Face.
Run this and paste your token when prompted.
"""
from huggingface_hub import login

print("Please enter your Hugging Face token.")
print("Get it from: https://huggingface.co/settings/tokens")
print()

token = input("Enter your token: ").strip()

try:
    login(token=token)
    print("\n✓ Successfully logged in to Hugging Face!")
    print("You can now run: python prepare_dataset.py")
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("Please check your token and try again.")

