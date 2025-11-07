"""
Real-time visualization of the review analysis progress
"""

import os
import time
import pandas as pd
from datetime import datetime

def check_progress():
    """Check and display current progress"""
    input_file = "data/comments_3000.csv"
    output_file = "data/comments_analyzed.csv"
    
    # Get total reviews
    try:
        df_input = pd.read_csv(input_file)
        total_reviews = len(df_input)
    except:
        print("[ERROR] Cannot read input file")
        return
    
    # Check if output file exists
    if os.path.exists(output_file):
        try:
            df_output = pd.read_csv(output_file)
            processed = len(df_output)
            progress_pct = (processed / total_reviews) * 100
            
            # Check if analysis is complete (has sentiment and theme columns)
            if 'sentiment' in df_output.columns and 'theme' in df_output.columns:
                status = "COMPLETE"
            else:
                status = "IN PROGRESS"
            
            print("\n" + "=" * 70)
            print(f"Review Analysis Progress - {datetime.now().strftime('%H:%M:%S')}")
            print("=" * 70)
            print(f"\nStatus: {status}")
            print(f"Processed: {processed:,} / {total_reviews:,} reviews")
            print(f"Progress: {progress_pct:.1f}%")
            
            # Progress bar
            bar_length = 50
            filled = int(bar_length * progress_pct / 100)
            bar = "█" * filled + "░" * (bar_length - filled)
            print(f"[{bar}] {progress_pct:.1f}%")
            
            if status == "COMPLETE":
                print("\n" + "=" * 70)
                print("Analysis Complete! Summary:")
                print("=" * 70)
                
                print(f"\nTotal reviews: {len(df_output)}")
                
                print(f"\nSentiment distribution:")
                sentiment_counts = df_output['sentiment'].value_counts()
                for sentiment, count in sentiment_counts.items():
                    pct = (count / len(df_output)) * 100
                    print(f"  {sentiment:10s}: {count:4d} ({pct:5.1f}%)")
                
                print(f"\nTheme distribution:")
                theme_counts = df_output['theme'].value_counts()
                for theme, count in theme_counts.items():
                    pct = (count / len(df_output)) * 100
                    print(f"  {theme:10s}: {count:4d} ({pct:5.1f}%)")
                
                print(f"\nSentiment by Language:")
                sentiment_by_lang = pd.crosstab(df_output['lang'], df_output['sentiment'])
                print(sentiment_by_lang)
                
                print(f"\nTheme by Language:")
                theme_by_lang = pd.crosstab(df_output['lang'], df_output['theme'])
                print(theme_by_lang)
                
                print("\n" + "=" * 70)
                return True
            else:
                print(f"\nRemaining: {total_reviews - processed:,} reviews")
                print(f"Estimated batches remaining: {(total_reviews - processed) // 15}")
                return False
                
        except Exception as e:
            print(f"[ERROR] Error reading output file: {e}")
            return False
    else:
        print("\n" + "=" * 70)
        print(f"Review Analysis Progress - {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 70)
        print(f"\nStatus: NOT STARTED")
        print(f"Total reviews to process: {total_reviews:,}")
        print(f"Output file not created yet.")
        print(f"\nWaiting for analysis to start...")
        return False

def monitor_loop(interval=5):
    """Monitor progress in a loop"""
    print("Starting progress monitor...")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            os.system('clear' if os.name != 'nt' else 'cls')  # Clear screen
            complete = check_progress()
            if complete:
                print("\n[OK] Analysis complete! Monitoring stopped.")
                break
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user.")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "loop":
        monitor_loop()
    else:
        check_progress()

