"""
Sentiment Analysis using GPT-4o
Analyzes comments using GPT-4o for better precision in sentiment and subject extraction.
"""

import pandas as pd
import os
import json
from openai import OpenAI

# ============================================================================
# Configuration
# ============================================================================
INPUT_FILE = "data/comments_3000.csv"
NUM_EXAMPLES = 10  # Process only first 10 comments for now

# ============================================================================
# Initialize OpenAI Client
# ============================================================================

def get_openai_client():
    """Initialize OpenAI client with API key from environment"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not found in environment variables.\n"
            "Please set it: export OPENAI_API_KEY=your_key_here"
        )
    return OpenAI(api_key=api_key)

# ============================================================================
# GPT-4o Analysis Function
# ============================================================================

def analyze_comment_with_gpt4(client, text, lang):
    """
    Use GPT-4o to analyze sentiment and extract subject/theme.
    Returns (sentiment, subject) tuple.
    """
    
    # Create prompt for GPT-4o
    lang_name = "French" if lang == "fr" else "English"
    
    prompt = f"""Analyze the following {lang_name} product review comment and provide:
1. Sentiment: one word only - "positive", "negative", or "neutral"
2. Subject/Theme: one simple word or short expression (2-3 words max) describing the main topic/theme

Comment: "{text}"

Respond in JSON format only:
{{
    "sentiment": "positive|negative|neutral",
    "subject": "one word or short phrase"
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an expert at analyzing product reviews. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        # Parse response
        result = json.loads(response.choices[0].message.content)
        sentiment = result.get("sentiment", "neutral").lower()
        subject = result.get("subject", "general")
        
        # Validate sentiment
        if sentiment not in ["positive", "negative", "neutral"]:
            sentiment = "neutral"
        
        return sentiment, subject
        
    except Exception as e:
        print(f"    [WARNING] Error analyzing comment: {e}")
        return "neutral", "general"

# ============================================================================
# Main Processing
# ============================================================================

print("=" * 60)
print("Sentiment Analysis using GPT-4o")
print("=" * 60)

# Load data
print(f"\n[1] Loading data from {INPUT_FILE}...")
df = pd.read_csv(INPUT_FILE)
print(f"[OK] Loaded {len(df)} comments")

# Take only first NUM_EXAMPLES
df_sample = df.head(NUM_EXAMPLES).copy()
print(f"[OK] Processing first {len(df_sample)} comments as examples")

# Initialize OpenAI client
print(f"\n[2] Initializing GPT-4o client...")
try:
    client = get_openai_client()
    print(f"[OK] OpenAI client initialized")
except Exception as e:
    print(f"[ERROR] {e}")
    exit(1)

# Process each comment
print(f"\n[3] Analyzing comments with GPT-4o...")
print("    This may take a moment...\n")

sentiments = []
subjects = []

for idx, row in df_sample.iterrows():
    text = row['text']
    lang = row.get('lang', 'en')
    
    # Truncate very long comments (GPT-4o has token limits)
    if len(text) > 2000:
        text = text[:2000] + "..."
    
    print(f"  [{idx+1}/{len(df_sample)}] Analyzing comment...")
    
    # Analyze with GPT-4o
    sentiment, subject = analyze_comment_with_gpt4(client, text, lang)
    
    sentiments.append(sentiment)
    subjects.append(subject)
    
    print(f"       -> Sentiment: {sentiment}, Subject: {subject}")

# Add new columns
df_sample['sentiment'] = sentiments
df_sample['subject'] = subjects

print(f"\n[OK] Analysis complete!")

# ============================================================================
# Show Examples
# ============================================================================

print("\n" + "=" * 60)
print("Examples - Layout: Comment | Language | Sentiment | Subject")
print("=" * 60)

# Format output with the requested layout
print(f"\n{'Comment':<60} {'Lang':<6} {'Sentiment':<10} {'Subject':<25}")
print("-" * 105)

for idx, row in df_sample.iterrows():
    comment = str(row['text'])
    # Truncate long comments for display
    if len(comment) > 57:
        comment = comment[:54] + "..."
    # Replace newlines with spaces for cleaner display
    comment = comment.replace('\n', ' ').replace('\r', ' ')
    
    lang = str(row['lang'])
    sentiment = str(row['sentiment'])
    subject = str(row['subject'])
    
    print(f"{comment:<60} {lang:<6} {sentiment:<10} {subject:<25}")

# ============================================================================
# Statistics
# ============================================================================

print("\n" + "=" * 60)
print("Statistics (from analyzed samples)")
print("=" * 60)

print(f"\nTotal comments analyzed: {len(df_sample)}")
print(f"\nSentiment distribution:")
sentiment_counts = df_sample['sentiment'].value_counts()
for sentiment, count in sentiment_counts.items():
    pct = (count / len(df_sample)) * 100
    print(f"  {sentiment:10s}: {count:2d} ({pct:5.1f}%)")

print(f"\nSubject/Theme distribution:")
subject_counts = df_sample['subject'].value_counts()
for subject, count in subject_counts.items():
    pct = (count / len(df_sample)) * 100
    print(f"  {subject:25s}: {count:2d} ({pct:5.1f}%)")

print(f"\nSentiment by language:")
if len(df_sample) > 0:
    sentiment_by_lang = pd.crosstab(df_sample['lang'], df_sample['sentiment'])
    print(sentiment_by_lang)

# ============================================================================
# Save Results
# ============================================================================

output_file = "data/comments_sentiment_examples.csv"
print(f"\n[4] Saving results to {output_file}...")

# Reorder columns: comment, language, sentiment, subject
output_columns = ['text', 'lang', 'sentiment', 'subject']
# Keep other columns if they exist
other_cols = [col for col in df_sample.columns if col not in output_columns]
final_columns = output_columns + other_cols

df_sample[final_columns].to_csv(output_file, index=False)
print(f"[OK] Saved to {output_file}")

print("\n" + "=" * 60)
print("[OK] Analysis complete!")
print("=" * 60)

