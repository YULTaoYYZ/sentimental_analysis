# Hugging Face Setup Guide

## Do You Need an API Key?

**Short answer: Yes, you'll need a Hugging Face token (it's free!)**

Even for public datasets, Hugging Face sometimes requires authentication. Getting a token is free and easy.

## How to Get a Free Hugging Face Token

### Step 1: Create a Hugging Face Account
1. Go to https://huggingface.co/join
2. Sign up for a free account (email or GitHub)

### Step 2: Get Your Access Token
1. Go to https://huggingface.co/settings/tokens
2. Click "New token"
3. Give it a name (e.g., "dataset_access")
4. Select "Read" permissions
5. Click "Generate token"
6. **Copy the token** (you won't see it again!)

### Step 3: Use the Token

**Option A: Login via CLI (Recommended)**
```bash
pip install huggingface_hub
huggingface-cli login
# Paste your token when prompted
```

**Option B: Set Environment Variable**
```bash
# Windows (PowerShell)
$env:HF_TOKEN="your_token_here"

# Windows (CMD)
set HF_TOKEN=your_token_here

# Linux/Mac
export HF_TOKEN="your_token_here"
```

**Option C: Use in Python Script**
```python
from huggingface_hub import login
login(token="your_token_here")
```

## Alternative: Accept Dataset Terms

Some datasets just require accepting terms:
1. Visit https://huggingface.co/datasets/amazon_reviews_multi
2. Click "Agree and access repository"
3. Then try running the script again

## Test Your Setup

After setting up, test with:
```bash
python -c "from datasets import load_dataset; print('Success!')"
```

