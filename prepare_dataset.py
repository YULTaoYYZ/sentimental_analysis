"""
Dataset Preparation Script
Loads bilingual Amazon reviews (70% French, 30% English) from Hugging Face
and saves to CSV and Parquet formats.
"""

import os
import pandas as pd
import random
from datasets import load_dataset
from huggingface_hub import login

# Set random seed for reproducibility
random.seed(42)

# ============================================================================
# Configuration
# ============================================================================
TARGET_TOTAL = 3000
FRENCH_RATIO = 0.7
FRENCH_COUNT = int(TARGET_TOTAL * FRENCH_RATIO)  # 2100
ENGLISH_COUNT = TARGET_TOTAL - FRENCH_COUNT       # 900
MIN_TEXT_LENGTH = 10

# ============================================================================
# Setup: Create data directory
# ============================================================================
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
print(f"[OK] Data directory '{DATA_DIR}' ready")

# ============================================================================
# Authentication: Handle Hugging Face token
# ============================================================================
hf_token = os.getenv("HF_TOKEN")
if hf_token:
    try:
        login(token=hf_token)
        print("[OK] Authenticated with Hugging Face using HF_TOKEN")
    except Exception as e:
        print(f"[WARNING] Could not authenticate with HF_TOKEN: {e}")
        print("  Continuing without authentication (may fail if dataset requires it)")
else:
    print("[INFO] No HF_TOKEN found in environment")
    print("  If authentication fails, set: export HF_TOKEN=your_token")

# ============================================================================
# Step 1: Load datasets from Hugging Face
# ============================================================================
print("\n" + "=" * 60)
print("Step 1: Loading datasets from Hugging Face")
print("=" * 60)

try:
    print("Loading French dataset...")
    # Try loading without trust_remote_code first
    try:
        fr_ds = load_dataset("mteb/amazon_reviews_multi", "fr", split="train")
    except RuntimeError as e:
        if "Dataset scripts are no longer supported" in str(e) or "trust_remote_code" in str(e).lower():
            # Fallback: try with the original dataset name
            print("  Trying alternative dataset name...")
            fr_ds = load_dataset("amazon_reviews_multi", "fr", split="train")
        else:
            raise
    print(f"[OK] Loaded {len(fr_ds)} French reviews")
except Exception as e:
    print(f"[ERROR] Error loading French dataset: {e}")
    print("\nNote: This dataset may require accepting terms at:")
    print("  https://huggingface.co/datasets/mteb/amazon_reviews_multi")
    raise

try:
    print("Loading English dataset...")
    # Try loading without trust_remote_code first
    try:
        en_ds = load_dataset("mteb/amazon_reviews_multi", "en", split="train")
    except RuntimeError as e:
        if "Dataset scripts are no longer supported" in str(e) or "trust_remote_code" in str(e).lower():
            # Fallback: try with the original dataset name
            print("  Trying alternative dataset name...")
            en_ds = load_dataset("amazon_reviews_multi", "en", split="train")
        else:
            raise
    print(f"[OK] Loaded {len(en_ds)} English reviews")
except Exception as e:
    print(f"[ERROR] Error loading English dataset: {e}")
    print("\nNote: This dataset may require accepting terms at:")
    print("  https://huggingface.co/datasets/mteb/amazon_reviews_multi")
    raise

# ============================================================================
# Step 2: Convert to DataFrames and extract text/rating
# ============================================================================
print("\n" + "=" * 60)
print("Step 2: Converting to DataFrames")
print("=" * 60)

def extract_data(dataset, lang):
    """
    Extract text and rating from dataset.
    Handles different possible column names.
    """
    # Get column names
    cols = dataset.column_names
    
    # Find text column (try common names)
    text_col = None
    for col_name in ["review_body", "reviewText", "text", "content"]:
        if col_name in cols:
            text_col = col_name
            break
    
    if not text_col:
        raise ValueError(f"Could not find text column in {cols}")
    
    # Find rating column (try common names)
    rating_col = None
    for col_name in ["stars", "rating", "overall", "score"]:
        if col_name in cols:
            rating_col = col_name
            break
    
    # Extract data
    texts = dataset[text_col]
    ratings = dataset[rating_col] if rating_col else [None] * len(dataset)
    
    # Create DataFrame
    df = pd.DataFrame({
        "text": texts,
        "rating": ratings,
        "lang": lang
    })
    
    return df

print("Extracting French data...")
fr_df = extract_data(fr_ds, "fr")
print(f"[OK] Extracted {len(fr_df)} French rows")

print("Extracting English data...")
en_df = extract_data(en_ds, "en")
print(f"[OK] Extracted {len(en_df)} English rows")

# ============================================================================
# Step 3: Clean data
# ============================================================================
print("\n" + "=" * 60)
print("Step 3: Cleaning data")
print("=" * 60)

def clean_dataframe(df):
    """
    Clean DataFrame:
    - Convert text to string
    - Strip whitespace
    - Remove rows with text shorter than MIN_TEXT_LENGTH
    - Remove rows with missing text
    """
    initial_count = len(df)
    
    # Convert to string and strip
    df["text"] = df["text"].astype(str).str.strip()
    
    # Remove empty/very short texts
    df = df[df["text"].str.len() >= MIN_TEXT_LENGTH]
    
    # Remove rows with missing text
    df = df.dropna(subset=["text"])
    
    final_count = len(df)
    removed = initial_count - final_count
    
    return df, removed

print(f"Cleaning French data (min length: {MIN_TEXT_LENGTH} chars)...")
fr_df, fr_removed = clean_dataframe(fr_df)
print(f"[OK] Cleaned: {len(fr_df)} rows remaining ({fr_removed} removed)")

print(f"Cleaning English data (min length: {MIN_TEXT_LENGTH} chars)...")
en_df, en_removed = clean_dataframe(en_df)
print(f"[OK] Cleaned: {len(en_df)} rows remaining ({en_removed} removed)")

# ============================================================================
# Step 4: Sample data
# ============================================================================
print("\n" + "=" * 60)
print("Step 4: Sampling data")
print("=" * 60)

# Calculate actual sample sizes (may be less if dataset is smaller)
actual_fr_count = min(len(fr_df), FRENCH_COUNT)
actual_en_count = min(len(en_df), ENGLISH_COUNT)

print(f"Target: {FRENCH_COUNT} French, {ENGLISH_COUNT} English")
print(f"Available: {len(fr_df)} French, {len(en_df)} English")
print(f"Sampling: {actual_fr_count} French, {actual_en_count} English")

# Sample with fixed random state for reproducibility
fr_sample = fr_df.sample(n=actual_fr_count, random_state=42)
en_sample = en_df.sample(n=actual_en_count, random_state=42)

# Combine and shuffle
combined = pd.concat([fr_sample, en_sample], ignore_index=True)
final_df = combined.sample(frac=1, random_state=42).reset_index(drop=True)

# Add metadata columns
final_df["source"] = "mteb/amazon_reviews_multi"
final_df["split"] = "train"

print(f"[OK] Final dataset: {len(final_df)} rows")

# ============================================================================
# Step 5: Save to files
# ============================================================================
print("\n" + "=" * 60)
print("Step 5: Saving to files")
print("=" * 60)

# Select columns for output (in specific order)
output_columns = ["text", "lang", "rating", "source", "split"]
output_df = final_df[output_columns]

# Save CSV
csv_path = os.path.join(DATA_DIR, "comments_3000.csv")
output_df.to_csv(csv_path, index=False)
print(f"[OK] Saved CSV: {csv_path}")

# Save Parquet
parquet_path = os.path.join(DATA_DIR, "comments_3000.parquet")
output_df.to_parquet(parquet_path, index=False)
print(f"[OK] Saved Parquet: {parquet_path}")

# ============================================================================
# Step 6: Print summary
# ============================================================================
print("\n" + "=" * 60)
print("Summary")
print("=" * 60)

print(f"\nTotal rows: {len(final_df)}")
print(f"\nLanguage distribution:")
lang_counts = final_df["lang"].value_counts()
lang_ratios = final_df["lang"].value_counts(normalize=True)

for lang in ["fr", "en"]:
    count = lang_counts.get(lang, 0)
    ratio = lang_ratios.get(lang, 0.0)
    print(f"  {lang.upper()}: {count:4d} rows ({ratio:.1%})")

print(f"\nRating distribution:")
if final_df["rating"].notna().any():
    rating_counts = final_df["rating"].value_counts().sort_index()
    for rating, count in rating_counts.items():
        print(f"  {rating} stars: {count:4d} rows")
else:
    print("  No rating data available")

print(f"\nFiles saved:")
print(f"  - {csv_path}")
print(f"  - {parquet_path}")

print("\n" + "=" * 60)
print("[OK] Dataset preparation completed successfully!")
print("=" * 60)
