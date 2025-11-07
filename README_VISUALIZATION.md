# Review Analysis Visualization Guide

## Quick Start

### Option 1: One-time Status Check
```bash
python monitor_analysis.py
```

### Option 2: Continuous Monitoring (Auto-refresh every 3 seconds)
```bash
python monitor_analysis.py watch
```

## What You'll See

The visualization shows:
- **Status**: NOT STARTED / IN PROGRESS / COMPLETE
- **Progress Bar**: Visual representation of completion percentage
- **Statistics**: 
  - Sentiment distribution (positive/neutral/negative)
  - Theme distribution (Product/Price/Delivery/Service/Overall)
  - Language breakdown
- **Time Estimates**: Estimated time remaining

## Running the Analysis

To start the analysis:
```bash
python analyze_reviews_gpt.py
```

Then in another terminal, monitor progress:
```bash
python monitor_analysis.py watch
```

## Output Files

- **Input**: `data/comments_3000.csv` (3,000 reviews)
- **Output**: `data/comments_analyzed.csv` (with sentiment and theme columns)

## Expected Processing Time

- **Total Reviews**: 3,000
- **Batch Size**: 15 reviews per API call
- **Total Batches**: ~200 batches
- **Estimated Time**: 5-10 minutes
- **Estimated Cost**: ~$0.13 USD

