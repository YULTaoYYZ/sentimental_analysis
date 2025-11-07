"""
Review Analysis Script using GPT-4o-mini
Analyzes product reviews for sentiment and theme classification.
"""

import os
import json
import time
import pandas as pd
from openai import OpenAI
from tqdm import tqdm
from typing import Dict, List, Tuple, Optional
import math

# ============================================================================
# Configuration
# ============================================================================

# Try multiple possible file locations
INPUT_FILE = None
possible_paths = [
    "data/comments_3000.csv",
    "comments_3000.csv",
    os.path.join(os.path.dirname(__file__), "data", "comments_3000.csv"),
    os.path.join(os.path.dirname(__file__), "comments_3000.csv")
]
for path in possible_paths:
    if os.path.exists(path):
        INPUT_FILE = path
        break
if INPUT_FILE is None:
    INPUT_FILE = "data/comments_3000.csv"  # Default, will show error if not found
OUTPUT_FILE = "data/comments_analyzed.csv"
MODEL = "gpt-4o-mini"
BATCH_SIZE = 15  # Process 15 comments per API call to optimize cost
MAX_RETRIES = 3
INITIAL_BACKOFF = 1  # seconds

# Pricing for GPT-4o-mini (as of 2024)
PRICE_INPUT_PER_1K = 0.00015   # $0.15 per 1M input tokens
PRICE_OUTPUT_PER_1K = 0.00060  # $0.60 per 1M output tokens
TOKENS_PER_REVIEW = 150         # Estimated tokens per review
OUTPUT_RATIO = 0.3              # 30% of tokens are output

# ============================================================================
# System Prompt
# ============================================================================

SYSTEM_PROMPT = """You are a multilingual sentiment and theme classifier for product reviews.

Your task is to classify each review into:
1. Sentiment: one of ["positive", "neutral", "negative"]
2. Theme: one of ["Product", "Price", "Delivery", "Service", "Overall"]

Theme definitions:
- "Product": product quality, design, usability, features, materials
- "Price": price, value, cost, affordability, worth
- "Delivery": shipping speed, packaging, arrival condition, logistics
- "Service": customer service, support, returns, refunds, after-sale support
- "Overall": overall satisfaction, general feeling, recommendation, general experience

Return ONLY valid JSON in this exact format:
{"sentiment": "positive|neutral|negative", "theme": "Product|Price|Delivery|Service|Overall"}

If the review mentions multiple themes, choose the PRIMARY theme (the main focus).
If sentiment is unclear, use "neutral"."""

# ============================================================================
# Cost Estimation Function
# ============================================================================

def estimate_cost(
    num_reviews: int,
    tokens_per_review: int = TOKENS_PER_REVIEW,
    price_in: float = PRICE_INPUT_PER_1K,
    price_out: float = PRICE_OUTPUT_PER_1K,
    ratio_out: float = OUTPUT_RATIO
) -> Tuple[int, float]:
    """
    Estimate total token usage and cost for processing reviews.
    
    Args:
        num_reviews: Number of reviews to process
        tokens_per_review: Estimated tokens per review
        price_in: Price per 1K input tokens
        price_out: Price per 1K output tokens
        ratio_out: Ratio of output tokens (0.3 = 30%)
    
    Returns:
        Tuple of (total_tokens, total_cost_usd)
    """
    total_tokens = num_reviews * tokens_per_review
    input_tokens = int(total_tokens * (1 - ratio_out))
    output_tokens = int(total_tokens * ratio_out)
    
    cost_input = (input_tokens / 1000) * price_in
    cost_output = (output_tokens / 1000) * price_out
    total_cost = cost_input + cost_output
    
    return total_tokens, total_cost

# ============================================================================
# OpenAI Client Initialization
# ============================================================================

def get_openai_client() -> OpenAI:
    """
    Initialize OpenAI client with API key from environment.
    
    Returns:
        OpenAI client instance
    
    Raises:
        ValueError: If OPENAI_API_KEY is not set
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable is not set.\n"
            "Please set it: export OPENAI_API_KEY=your_key_here\n"
            "Or on Windows: set OPENAI_API_KEY=your_key_here"
        )
    return OpenAI(api_key=api_key)

# ============================================================================
# Single Comment Analysis
# ============================================================================

def analyze_comment(
    client: OpenAI,
    text: str,
    lang: str,
    retry_count: int = 0
) -> Dict[str, str]:
    """
    Analyze a single comment using GPT-4o-mini.
    
    Args:
        client: OpenAI client instance
        text: Review text
        lang: Language code (e.g., 'fr', 'en')
        retry_count: Current retry attempt
    
    Returns:
        Dictionary with 'sentiment' and 'theme' keys
    
    Raises:
        Exception: If analysis fails after max retries
    """
    # Truncate very long comments to save tokens
    max_length = 2000
    if len(text) > max_length:
        text = text[:max_length] + "..."
    
    lang_name = "French" if lang == "fr" else "English" if lang == "en" else lang
    
    user_prompt = f"""Review text ({lang_name}):
{text}

Classify this review and return JSON only."""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,  # Low temperature for consistent classification
            response_format={"type": "json_object"}
        )
        
        # Parse JSON response
        result = json.loads(response.choices[0].message.content)
        
        # Validate sentiment
        sentiment = result.get("sentiment", "neutral").lower()
        if sentiment not in ["positive", "neutral", "negative"]:
            sentiment = "neutral"
        
        # Validate theme
        theme = result.get("theme", "Overall")
        valid_themes = ["Product", "Price", "Delivery", "Service", "Overall"]
        if theme not in valid_themes:
            theme = "Overall"
        
        return {
            "sentiment": sentiment,
            "theme": theme
        }
        
    except json.JSONDecodeError as e:
        if retry_count < MAX_RETRIES:
            time.sleep(INITIAL_BACKOFF * (2 ** retry_count))
            return analyze_comment(client, text, lang, retry_count + 1)
        else:
            print(f"    [WARNING] JSON decode error after {MAX_RETRIES} retries: {e}")
            return {"sentiment": "neutral", "theme": "Overall"}
    
    except Exception as e:
        if retry_count < MAX_RETRIES:
            backoff_time = INITIAL_BACKOFF * (2 ** retry_count)
            print(f"    [RETRY] Error (attempt {retry_count + 1}/{MAX_RETRIES}): {e}")
            print(f"    [RETRY] Waiting {backoff_time}s before retry...")
            time.sleep(backoff_time)
            return analyze_comment(client, text, lang, retry_count + 1)
        else:
            print(f"    [ERROR] Failed after {MAX_RETRIES} retries: {e}")
            return {"sentiment": "neutral", "theme": "Overall"}

# ============================================================================
# Batch Analysis
# ============================================================================

def analyze_batch(
    client: OpenAI,
    texts: List[str],
    langs: List[str],
    retry_count: int = 0
) -> List[Dict[str, str]]:
    """
    Analyze a batch of comments in a single API call.
    
    Args:
        client: OpenAI client instance
        texts: List of review texts
        langs: List of language codes
        retry_count: Current retry attempt
    
    Returns:
        List of dictionaries with 'sentiment' and 'theme' keys
    """
    # Create batch prompt
    batch_items = []
    for i, (text, lang) in enumerate(zip(texts, langs)):
        lang_name = "French" if lang == "fr" else "English" if lang == "en" else lang
        # Truncate long texts
        text_truncated = text[:1500] + "..." if len(text) > 1500 else text
        batch_items.append(f"Review {i+1} ({lang_name}):\n{text_truncated}")
    
    batch_prompt = "\n\n---\n\n".join(batch_items)
    user_prompt = f"""Analyze the following {len(texts)} reviews. For each review, classify sentiment and theme.

Return a JSON array with one object per review in this format:
[
  {{"sentiment": "positive|neutral|negative", "theme": "Product|Price|Delivery|Service|Overall"}},
  ...
]

{batch_prompt}"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        # Parse response
        result = json.loads(response.choices[0].message.content)
        
        # Handle different response formats
        if isinstance(result, list):
            results = result
        elif "reviews" in result:
            results = result["reviews"]
        elif "results" in result:
            results = result["results"]
        else:
            # Try to extract array from any key
            results = list(result.values())[0] if result else []
        
        # Validate and normalize results
        validated_results = []
        for i, item in enumerate(results):
            if not isinstance(item, dict):
                validated_results.append({"sentiment": "neutral", "theme": "Overall"})
                continue
            
            sentiment = item.get("sentiment", "neutral").lower()
            if sentiment not in ["positive", "neutral", "negative"]:
                sentiment = "neutral"
            
            theme = item.get("theme", "Overall")
            valid_themes = ["Product", "Price", "Delivery", "Service", "Overall"]
            if theme not in valid_themes:
                theme = "Overall"
            
            validated_results.append({
                "sentiment": sentiment,
                "theme": theme
            })
        
        # Ensure we have the right number of results
        while len(validated_results) < len(texts):
            validated_results.append({"sentiment": "neutral", "theme": "Overall"})
        
        return validated_results[:len(texts)]
        
    except Exception as e:
        if retry_count < MAX_RETRIES:
            backoff_time = INITIAL_BACKOFF * (2 ** retry_count)
            print(f"    [RETRY] Batch error (attempt {retry_count + 1}/{MAX_RETRIES}): {e}")
            print(f"    [RETRY] Waiting {backoff_time}s before retry...")
            time.sleep(backoff_time)
            return analyze_batch(client, texts, langs, retry_count + 1)
        else:
            print(f"    [ERROR] Batch failed after {MAX_RETRIES} retries: {e}")
            # Return neutral results for the batch
            return [{"sentiment": "neutral", "theme": "Overall"} for _ in texts]

# ============================================================================
# Main Processing Function
# ============================================================================

def process_reviews(df: pd.DataFrame, client: OpenAI) -> pd.DataFrame:
    """
    Process all reviews in batches.
    
    Args:
        df: DataFrame with 'text' and 'lang' columns
        client: OpenAI client instance
    
    Returns:
        DataFrame with added 'sentiment' and 'theme' columns
    """
    num_reviews = len(df)
    num_batches = math.ceil(num_reviews / BATCH_SIZE)
    
    print(f"\n[2] Processing {num_reviews} reviews in {num_batches} batches (batch size: {BATCH_SIZE})...")
    
    sentiments = []
    themes = []
    
    # Process in batches with progress bar
    with tqdm(total=num_reviews, desc="Analyzing reviews", unit="review") as pbar:
        for batch_idx in range(num_batches):
            start_idx = batch_idx * BATCH_SIZE
            end_idx = min(start_idx + BATCH_SIZE, num_reviews)
            
            batch_texts = df['text'].iloc[start_idx:end_idx].tolist()
            batch_langs = df['lang'].iloc[start_idx:end_idx].tolist()
            
            # Analyze batch
            batch_results = analyze_batch(client, batch_texts, batch_langs)
            
            # Extract results
            for result in batch_results:
                sentiments.append(result['sentiment'])
                themes.append(result['theme'])
            
            # Update progress bar
            pbar.update(len(batch_texts))
            
            # Small delay to avoid rate limiting
            if batch_idx < num_batches - 1:
                time.sleep(0.5)
    
    # Add columns to dataframe
    df_result = df.copy()
    df_result['sentiment'] = sentiments
    df_result['theme'] = themes
    
    return df_result

# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Main execution function."""
    print("=" * 70)
    print("Review Analysis using GPT-4o-mini")
    print("=" * 70)
    
    # Load data
    print(f"\n[1] Loading data from {INPUT_FILE}...")
    try:
        # Try to find the file in multiple locations
        file_path = None
        if os.path.exists(INPUT_FILE):
            file_path = os.path.abspath(INPUT_FILE)
        else:
            # Try alternative paths
            script_dir = os.path.dirname(os.path.abspath(__file__))
            alt_paths = [
                os.path.join(script_dir, INPUT_FILE),
                os.path.join(script_dir, "data", "comments_3000.csv"),
                os.path.join(script_dir, "comments_3000.csv"),
            ]
            for alt_path in alt_paths:
                if os.path.exists(alt_path):
                    file_path = os.path.abspath(alt_path)
                    break
        
        if file_path is None or not os.path.exists(file_path):
            print(f"[ERROR] File not found: {INPUT_FILE}")
            print(f"[INFO] Current directory: {os.getcwd()}")
            print(f"[INFO] Script directory: {os.path.dirname(os.path.abspath(__file__))}")
            if os.path.exists('data'):
                print(f"[INFO] Files in data/: {os.listdir('data')}")
            else:
                print(f"[INFO] data/ directory does not exist")
            print(f"[INFO] Please ensure data/comments_3000.csv exists")
            return
        
        df = pd.read_csv(file_path)
        print(f"[OK] Loaded {len(df)} reviews from {file_path}")
    except FileNotFoundError:
        print(f"[ERROR] File not found: {INPUT_FILE}")
        print(f"[INFO] Current directory: {os.getcwd()}")
        print(f"[INFO] Files in data/: {os.listdir('data') if os.path.exists('data') else 'data/ does not exist'}")
        return
    except Exception as e:
        print(f"[ERROR] Error loading file: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Validate required columns
    required_cols = ['text', 'lang']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"[ERROR] Missing required columns: {missing_cols}")
        return
    
    # Estimate cost
    print(f"\n[COST ESTIMATE]")
    total_tokens, estimated_cost = estimate_cost(len(df))
    print(f"  Estimated tokens: {total_tokens:,}")
    print(f"  Estimated cost: ${estimated_cost:.4f}")
    print(f"  (Using batch size: {BATCH_SIZE} reviews per API call)")
    
    # Initialize OpenAI client
    print(f"\n[2] Initializing OpenAI client...")
    try:
        client = get_openai_client()
        print(f"[OK] Client initialized (model: {MODEL})")
    except ValueError as e:
        print(f"[ERROR] {e}")
        return
    
    # Process reviews
    try:
        df_result = process_reviews(df, client)
    except KeyboardInterrupt:
        print("\n[WARNING] Processing interrupted by user")
        return
    except Exception as e:
        print(f"[ERROR] Processing failed: {e}")
        return
    
    # Save results
    print(f"\n[3] Saving results to {OUTPUT_FILE}...")
    try:
        df_result.to_csv(OUTPUT_FILE, index=False)
        print(f"[OK] Saved {len(df_result)} reviews to {OUTPUT_FILE}")
    except Exception as e:
        print(f"[ERROR] Error saving file: {e}")
        return
    
    # Print summary
    print("\n" + "=" * 70)
    print("Summary Statistics")
    print("=" * 70)
    
    print(f"\nTotal reviews analyzed: {len(df_result)}")
    
    print(f"\nSentiment distribution:")
    sentiment_counts = df_result['sentiment'].value_counts()
    for sentiment, count in sentiment_counts.items():
        pct = (count / len(df_result)) * 100
        print(f"  {sentiment:10s}: {count:4d} ({pct:5.1f}%)")
    
    print(f"\nTheme distribution:")
    theme_counts = df_result['theme'].value_counts()
    for theme, count in theme_counts.items():
        pct = (count / len(df_result)) * 100
        print(f"  {theme:10s}: {count:4d} ({pct:5.1f}%)")
    
    print(f"\nSentiment by Language:")
    sentiment_by_lang = pd.crosstab(df_result['lang'], df_result['sentiment'])
    print(sentiment_by_lang)
    
    print(f"\nTheme by Language:")
    theme_by_lang = pd.crosstab(df_result['lang'], df_result['theme'])
    print(theme_by_lang)
    
    print("\n" + "=" * 70)
    print("[OK] Analysis complete!")
    print("=" * 70)

if __name__ == "__main__":
    main()

