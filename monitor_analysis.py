"""
Real-time monitoring and visualization of review analysis progress
"""

import os
import time
import pandas as pd
from datetime import datetime
import sys

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def get_file_size(filepath):
    """Get file size in KB"""
    if os.path.exists(filepath):
        return os.path.getsize(filepath) / 1024
    return 0

def visualize_progress():
    """Display current progress with visual indicators"""
    input_file = "data/comments_3000.csv"
    output_file = "data/comments_analyzed.csv"
    
    # Get total reviews
    try:
        df_input = pd.read_csv(input_file)
        total_reviews = len(df_input)
    except Exception as e:
        print(f"[ERROR] Cannot read input file: {e}")
        return False
    
    clear_screen()
    print("=" * 80)
    print(" " * 25 + "REVIEW ANALYSIS PROGRESS")
    print("=" * 80)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check output file
    if os.path.exists(output_file):
        try:
            df_output = pd.read_csv(output_file)
            processed = len(df_output)
            progress_pct = min(100, (processed / total_reviews) * 100)
            
            # Check completion status
            has_sentiment = 'sentiment' in df_output.columns
            has_theme = 'theme' in df_output.columns
            is_complete = has_sentiment and has_theme and processed >= total_reviews
            
            # Status
            if is_complete:
                status = "✓ COMPLETE"
                status_color = "GREEN"
            elif has_sentiment and has_theme:
                status = "→ IN PROGRESS"
                status_color = "YELLOW"
            else:
                status = "→ INITIALIZING"
                status_color = "YELLOW"
            
            print(f"Status: {status}")
            print(f"Total Reviews: {total_reviews:,}")
            print(f"Processed: {processed:,}")
            print(f"Remaining: {total_reviews - processed:,}")
            print(f"Progress: {progress_pct:.1f}%")
            print()
            
            # Visual progress bar
            bar_width = 60
            filled = int(bar_width * progress_pct / 100)
            empty = bar_width - filled
            bar = "█" * filled + "░" * empty
            print(f"[{bar}] {progress_pct:.1f}%")
            print()
            
            # File info
            file_size = get_file_size(output_file)
            print(f"Output file size: {file_size:.1f} KB")
            print()
            
            # If complete or has data, show statistics
            if has_sentiment and has_theme and processed > 0:
                print("-" * 80)
                print("CURRENT STATISTICS (from processed reviews):")
                print("-" * 80)
                
                print(f"\nSentiment distribution ({processed} reviews):")
                sentiment_counts = df_output['sentiment'].value_counts()
                for sentiment, count in sentiment_counts.items():
                    pct = (count / processed) * 100
                    bar_sent = "█" * int(pct / 2)
                    print(f"  {sentiment:10s}: {count:4d} ({pct:5.1f}%) {bar_sent}")
                
                print(f"\nTheme distribution ({processed} reviews):")
                theme_counts = df_output['theme'].value_counts()
                for theme, count in theme_counts.items():
                    pct = (count / processed) * 100
                    bar_theme = "█" * int(pct / 2)
                    print(f"  {theme:10s}: {count:4d} ({pct:5.1f}%) {bar_theme}")
                
                if processed >= 100:  # Show language breakdown if enough data
                    print(f"\nSentiment by Language:")
                    try:
                        sentiment_by_lang = pd.crosstab(df_output['lang'], df_output['sentiment'])
                        print(sentiment_by_lang.to_string())
                    except:
                        pass
            
            # Estimate time remaining
            if processed > 0 and not is_complete:
                batches_remaining = (total_reviews - processed) / 15
                # Rough estimate: 2-3 seconds per batch
                est_seconds = batches_remaining * 2.5
                est_minutes = est_seconds / 60
                print()
                print(f"Estimated time remaining: ~{est_minutes:.1f} minutes ({int(batches_remaining)} batches)")
            
            return is_complete
            
        except Exception as e:
            print(f"[ERROR] Error reading output file: {e}")
            return False
    else:
        print("Status: ⏳ NOT STARTED")
        print(f"Total Reviews: {total_reviews:,}")
        print()
        print("Waiting for analysis to begin...")
        print("(The script should create the output file soon)")
        print()
        print("Expected output file: data/comments_analyzed.csv")
        return False

def monitor_continuous(interval=3):
    """Monitor progress continuously"""
    print("Starting continuous monitoring...")
    print("Press Ctrl+C to stop\n")
    time.sleep(1)
    
    try:
        while True:
            complete = visualize_progress()
            if complete:
                print("\n" + "=" * 80)
                print(" " * 30 + "ANALYSIS COMPLETE!")
                print("=" * 80)
                print("\nFinal results saved to: data/comments_analyzed.csv")
                break
            print("\n" + "-" * 80)
            print(f"Refreshing in {interval} seconds... (Press Ctrl+C to stop)")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user.")
        visualize_progress()  # Show final status

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "watch":
        monitor_continuous()
    else:
        visualize_progress()

