# Review Analysis Dashboard

Interactive web dashboard for visualizing sentiment and theme analysis results.

## Features

📊 **Visualizations:**
- Pie charts for sentiment and theme distributions
- Bar charts for sentiment/theme by language
- Cross-analysis heatmaps
- Interactive filters

📈 **Statistics:**
- Key metrics (total reviews, sentiment percentages)
- Detailed breakdowns by language
- Sentiment-theme correlations
- Sample reviews with filters

💡 **Insights:**
- Most common sentiment and theme
- Language distribution
- Positive/negative theme analysis

## Installation

```bash
pip install -r requirements_dashboard.txt
```

Or install manually:
```bash
pip install streamlit pandas plotly
```

## Running the Dashboard

### Windows:
```bash
run_dashboard.bat
```

Or:
```bash
streamlit run dashboard.py
```

### Linux/Mac:
```bash
chmod +x run_dashboard.sh
./run_dashboard.sh
```

Or:
```bash
streamlit run dashboard.py
```

## Usage

1. **Start the dashboard** - The dashboard will open in your default web browser
2. **Use filters** - Use the sidebar to filter by:
   - Language (fr/en)
   - Sentiment (positive/negative/neutral)
   - Theme (Product/Price/Delivery/Service/Overall)
3. **Explore visualizations** - Click and hover on charts for details
4. **View samples** - Scroll down to see sample reviews with filters

## Dashboard Sections

1. **Key Metrics** - Overview statistics at a glance
2. **Sentiment Distribution** - Pie chart showing sentiment breakdown
3. **Theme Distribution** - Pie chart showing theme breakdown
4. **Sentiment by Language** - Bar chart comparing sentiments across languages
5. **Theme by Language** - Bar chart comparing themes across languages
6. **Sentiment vs Theme** - Cross-analysis showing relationships
7. **Heatmap** - Visual correlation matrix
8. **Sample Reviews** - Interactive review browser
9. **Key Insights** - Automated insights and statistics

## Data Requirements

The dashboard expects `data/comments_analyzed.csv` with columns:
- `text` - Review text
- `lang` - Language code (fr/en)
- `sentiment` - positive/neutral/negative
- `theme` - Product/Price/Delivery/Service/Overall

## Troubleshooting

**Dashboard won't start:**
- Make sure `data/comments_analyzed.csv` exists
- Check that all dependencies are installed
- Verify you're in the correct directory

**Charts not showing:**
- Check browser console for errors
- Ensure data file is properly formatted
- Try refreshing the page

**Port already in use:**
- Streamlit uses port 8501 by default
- Use `streamlit run dashboard.py --server.port 8502` to use a different port

