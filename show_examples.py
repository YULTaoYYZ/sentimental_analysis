"""Display examples in the requested format"""
import pandas as pd

df = pd.read_csv('data/comments_sentiment_examples.csv')

print("\n" + "=" * 100)
print("EXAMPLES - Layout: Comment | Language | Sentiment | Subject")
print("=" * 100 + "\n")

for i, row in df.iterrows():
    comment = str(row['text'])
    # Clean up newlines
    comment = comment.replace('\n', ' ').replace('\r', ' ')
    # Truncate if too long
    if len(comment) > 200:
        comment = comment[:197] + "..."
    
    lang = row['lang']
    sentiment = row['sentiment']
    subject = row['subject']
    
    print(f"Example {i+1}:")
    print(f"  Comment:  {comment}")
    print(f"  Language: {lang} | Sentiment: {sentiment} | Subject: {subject}")
    print()

