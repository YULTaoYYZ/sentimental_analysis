"""
Sentiment Analysis and Subject Extraction Script
Analyzes comments and adds sentiment (positive/negative/neutral) and subject/theme columns.
"""

import pandas as pd
import re
from collections import Counter
import os

# Try to use TextBlob for sentiment analysis (simple and works offline)
try:
    from textblob import TextBlob
    HAS_TEXTBLOB = True
except ImportError:
    HAS_TEXTBLOB = False
    print("[WARNING] TextBlob not installed. Using simple rule-based sentiment.")
    print("  Install with: pip install textblob")

# Try VADER for better sentiment analysis (works well with social media text)
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    HAS_VADER = True
except ImportError:
    HAS_VADER = False

# ============================================================================
# Configuration
# ============================================================================
INPUT_FILE = "data/comments_3000.csv"
OUTPUT_FILE = "data/comments_with_sentiment.csv"
NUM_EXAMPLES = 10

# ============================================================================
# Subject/Theme Extraction
# ============================================================================

# Common product/service categories (can be expanded)
SUBJECT_KEYWORDS = {
    'product_quality': ['quality', 'durable', 'solid', 'well made', 'cheap', 'broke', 'defective'],
    'delivery': ['delivery', 'shipping', 'arrived', 'fast', 'slow', 'late', 'package'],
    'price': ['price', 'expensive', 'affordable', 'cheap', 'worth', 'value', 'cost'],
    'customer_service': ['service', 'support', 'help', 'refund', 'return', 'customer'],
    'appearance': ['look', 'appearance', 'design', 'color', 'beautiful', 'ugly', 'style'],
    'functionality': ['work', 'function', 'easy', 'difficult', 'use', 'operate', 'feature'],
    'size': ['size', 'big', 'small', 'large', 'tiny', 'fit', 'dimension'],
    'material': ['material', 'fabric', 'plastic', 'metal', 'wood', 'leather'],
    'battery': ['battery', 'charge', 'power', 'last', 'duration', 'energy'],
    'sound': ['sound', 'audio', 'volume', 'loud', 'quiet', 'noise'],
    'screen': ['screen', 'display', 'resolution', 'bright', 'clear', 'pixel'],
    'comfort': ['comfortable', 'comfort', 'pain', 'hurt', 'soft', 'hard'],
    'recommendation': ['recommend', 'suggest', 'advise', 'buy', 'purchase'],
}

def extract_subject(text, lang='en'):
    """
    Extract subject/theme from text using keyword matching.
    Returns a simple word or expression.
    """
    if pd.isna(text) or not text:
        return "general"
    
    text_lower = str(text).lower()
    
    # Count matches for each category
    matches = {}
    for subject, keywords in SUBJECT_KEYWORDS.items():
        count = sum(1 for keyword in keywords if keyword in text_lower)
        if count > 0:
            matches[subject] = count
    
    if matches:
        # Return the category with most matches
        best_subject = max(matches, key=matches.get)
        # Convert to readable format
        return best_subject.replace('_', ' ')
    
    # If no matches, try to extract key nouns (simple approach)
    # Look for common product-related words
    product_words = ['product', 'item', 'thing', 'device', 'tool', 'gadget']
    for word in product_words:
        if word in text_lower:
            return "product"
    
    return "general"

# ============================================================================
# Sentiment Analysis
# ============================================================================

def analyze_sentiment_vader(text):
    """Use VADER sentiment analyzer (best for social media/reviews)"""
    analyzer = SentimentIntensityAnalyzer()
    scores = analyzer.polarity_scores(str(text))
    compound = scores['compound']
    
    if compound >= 0.05:
        return 'positive'
    elif compound <= -0.05:
        return 'negative'
    else:
        return 'neutral'

def analyze_sentiment_textblob(text, lang='en'):
    """Use TextBlob for sentiment analysis"""
    try:
        blob = TextBlob(str(text))
        # For non-English, try to detect language
        if lang != 'en':
            # TextBlob works best with English, but we can try
            pass
        
        polarity = blob.sentiment.polarity
        
        if polarity > 0.1:
            return 'positive'
        elif polarity < -0.1:
            return 'negative'
        else:
            return 'neutral'
    except:
        return 'neutral'

def analyze_sentiment_simple(text):
    """Simple rule-based sentiment (fallback)"""
    if pd.isna(text):
        return 'neutral'
    
    text_lower = str(text).lower()
    
    # Positive indicators
    positive_words = ['good', 'great', 'excellent', 'amazing', 'love', 'perfect', 
                     'wonderful', 'fantastic', 'awesome', 'best', 'happy', 'satisfied',
                     'recommend', 'pleased', 'impressed']
    
    # Negative indicators
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 
                     'disappointed', 'waste', 'broken', 'defective', 'poor', 
                     'useless', 'regret', 'return', 'refund']
    
    pos_count = sum(1 for word in positive_words if word in text_lower)
    neg_count = sum(1 for word in negative_words if word in text_lower)
    
    if pos_count > neg_count:
        return 'positive'
    elif neg_count > pos_count:
        return 'negative'
    else:
        return 'neutral'

def get_sentiment_analyzer():
    """Get the best available sentiment analyzer"""
    if HAS_VADER:
        return analyze_sentiment_vader
    elif HAS_TEXTBLOB:
        return analyze_sentiment_textblob
    else:
        return analyze_sentiment_simple

# ============================================================================
# Main Processing
# ============================================================================

print("=" * 60)
print("Sentiment Analysis and Subject Extraction")
print("=" * 60)

# Load data
print(f"\n[1] Loading data from {INPUT_FILE}...")
df = pd.read_csv(INPUT_FILE)
print(f"[OK] Loaded {len(df)} comments")

# Initialize sentiment analyzer
sentiment_func = get_sentiment_analyzer()
analyzer_name = "VADER" if HAS_VADER else ("TextBlob" if HAS_TEXTBLOB else "Simple rule-based")
print(f"[OK] Using {analyzer_name} for sentiment analysis")

# Process each comment
print(f"\n[2] Analyzing sentiment and extracting subjects...")
print("    This may take a moment...")

sentiments = []
subjects = []

for idx, row in df.iterrows():
    text = row['text']
    lang = row.get('lang', 'en')
    
    # Analyze sentiment
    sentiment = sentiment_func(text)
    sentiments.append(sentiment)
    
    # Extract subject
    subject = extract_subject(text, lang)
    subjects.append(subject)
    
    # Progress indicator
    if (idx + 1) % 500 == 0:
        print(f"    Processed {idx + 1}/{len(df)} comments...")

# Add new columns
df['sentiment'] = sentiments
df['subject'] = subjects

print(f"[OK] Analysis complete!")

# ============================================================================
# Save results
# ============================================================================

print(f"\n[3] Saving results to {OUTPUT_FILE}...")
# Reorder columns: comment, language, sentiment, subject
output_columns = ['text', 'lang', 'sentiment', 'subject']
# Keep other columns if they exist
other_cols = [col for col in df.columns if col not in output_columns]
final_columns = output_columns + other_cols

df[final_columns].to_csv(OUTPUT_FILE, index=False)
print(f"[OK] Saved to {OUTPUT_FILE}")

# ============================================================================
# Show Examples
# ============================================================================

print("\n" + "=" * 60)
print(f"Examples (showing {NUM_EXAMPLES} random samples)")
print("=" * 60)

# Show examples with the requested layout: comment, language, sentiment, subject
examples = df.sample(n=min(NUM_EXAMPLES, len(df)), random_state=42)

print(f"\n{'Comment':<50} {'Lang':<6} {'Sentiment':<10} {'Subject':<20}")
print("-" * 90)

for idx, row in examples.iterrows():
    comment = str(row['text'])
    # Truncate long comments
    if len(comment) > 47:
        comment = comment[:44] + "..."
    
    lang = str(row['lang'])
    sentiment = str(row['sentiment'])
    subject = str(row['subject'])
    
    print(f"{comment:<50} {lang:<6} {sentiment:<10} {subject:<20}")

# ============================================================================
# Statistics
# ============================================================================

print("\n" + "=" * 60)
print("Statistics")
print("=" * 60)

print(f"\nTotal comments: {len(df)}")
print(f"\nSentiment distribution:")
sentiment_counts = df['sentiment'].value_counts()
for sentiment, count in sentiment_counts.items():
    pct = (count / len(df)) * 100
    print(f"  {sentiment:10s}: {count:4d} ({pct:5.1f}%)")

print(f"\nTop 10 subjects/themes:")
subject_counts = df['subject'].value_counts().head(10)
for subject, count in subject_counts.items():
    pct = (count / len(df)) * 100
    print(f"  {subject:20s}: {count:4d} ({pct:5.1f}%)")

print(f"\nSentiment by language:")
sentiment_by_lang = pd.crosstab(df['lang'], df['sentiment'])
print(sentiment_by_lang)

print("\n" + "=" * 60)
print("[OK] Analysis complete!")
print("=" * 60)

