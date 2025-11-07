# Exercise: Sentiment Analysis - Amazon Review Analysis

**Exercise: Sentiment Analysis**  
A comprehensive Python project for analyzing bilingual (French/English) Amazon product reviews using OpenAI GPT-4o-mini for sentiment analysis and theme classification.

This is a standalone exercise project focused on sentiment and theme classification of product reviews.

## 📋 Overview

This project processes Amazon product reviews to:
- **Classify sentiment**: Positive, Neutral, or Negative
- **Identify themes**: Product, Price, Delivery, Service, or Overall
- **Visualize insights**: Interactive dashboard and professional PDF reports
- **Generate reports**: High-quality 2-page PDF reports suitable for LinkedIn publication

## 🎯 Features

- **Bilingual Analysis**: Supports French and English reviews
- **AI-Powered Classification**: Uses GPT-4o-mini for accurate sentiment and theme detection
- **Interactive Dashboard**: Streamlit-based visualization with LinkedIn-style UI
- **Professional Reports**: PDF generation with high-resolution charts (300 DPI)
- **Cost-Effective**: Batch processing and token optimization
- **Comprehensive Analytics**: Cross-language comparisons, sentiment-theme heatmaps, and detailed statistics

## 📁 Project Structure

```
exercise_sentimental_analysis/
├── src/                          # Source code (if organized)
├── data/                         # Data files (gitignored - contains sensitive review texts)
│   ├── comments_3000.csv         # Input dataset (3000 reviews)
│   └── comments_analyzed.csv     # Output with sentiment/theme classifications
├── outputs/                      # Generated reports and charts
│   ├── Review_Analysis_Report_final.pdf  # Main PDF report
│   └── figures/                  # Chart images
├── prepare_dataset.py            # Dataset preparation script
├── analyze_reviews_gpt.py        # Main analysis script (GPT-4o-mini)
├── dashboard.py                  # Streamlit interactive dashboard
├── generate_final_report.py      # PDF report generator
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key
- Hugging Face account (for dataset access)

### Installation

1. **Navigate to the exercise directory**
   ```bash
   cd exercise_sentimental_analysis
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements_dashboard.txt  # For dashboard
   ```

3. **Set up environment variables**
   ```bash
   # OpenAI API Key (required for analysis)
   export OPENAI_API_KEY="your_openai_api_key_here"
   
   # Hugging Face Token (required for dataset download)
   export HF_TOKEN="your_huggingface_token_here"
   ```

   **Windows:**
   ```cmd
   set OPENAI_API_KEY=your_openai_api_key_here
   set HF_TOKEN=your_huggingface_token_here
   ```

### Usage

#### 1. Prepare Dataset

Download and prepare the Amazon reviews dataset:

```bash
python prepare_dataset.py
```

This script:
- Downloads bilingual reviews from Hugging Face (`mteb/amazon_reviews_multi`)
- Cleans and samples ~3000 reviews (70% French, 30% English)
- Saves to `data/comments_3000.csv`

#### 2. Analyze Reviews

Run sentiment and theme analysis:

```bash
python analyze_reviews_gpt.py
```

This script:
- Processes reviews using GPT-4o-mini
- Classifies sentiment (positive/neutral/negative)
- Identifies themes (Product/Price/Delivery/Service/Overall)
- Saves results to `data/comments_analyzed.csv`
- Provides cost estimates and summary statistics

#### 3. View Interactive Dashboard

Launch the Streamlit dashboard:

```bash
streamlit run dashboard.py
```

Or use the provided scripts:
- **Windows**: `run_dashboard.bat` or `run_dashboard_conda.bat`
- **Linux/Mac**: `run_dashboard.sh`

#### 4. Generate PDF Report

Create a professional PDF report:

```bash
python generate_final_report.py
```

Output: `outputs/Review_Analysis_Report_final.pdf`

## 📊 Data Source

- **Dataset**: `mteb/amazon_reviews_multi` from Hugging Face
- **Languages**: French (FR) and English (EN)
- **Sample Size**: ~3,000 reviews
- **Distribution**: 70% French, 30% English

## 🔧 Configuration

### Model Settings

- **Model**: GPT-4o-mini
- **Batch Size**: 15 reviews per API call
- **Estimated Cost**: ~$0.13 for 3,000 reviews (~450k tokens)

### Classification Categories

**Sentiment:**
- `positive`: Favorable review
- `neutral`: Neutral or balanced review
- `negative`: Unfavorable review

**Theme:**
- `Product`: Quality, design, usability, features
- `Price`: Cost, value, affordability
- `Delivery`: Shipping, packaging, logistics
- `Service`: Customer support, returns, after-sale
- `Overall`: General satisfaction, recommendations

## 📈 Outputs

### CSV Files
- `data/comments_analyzed.csv`: Full analysis results with columns:
  - `text`: Review text
  - `lang`: Language (fr/en)
  - `sentiment`: Classification result
  - `theme`: Theme classification

### PDF Report
- **Format**: A4 portrait, 2 pages
- **Content**: 
  - Overview metrics and charts
  - Language comparison analysis
  - Sentiment × Theme cross-analysis
  - Key insights and sample reviews
- **Quality**: 300 DPI charts, professional layout

### Dashboard
- Interactive filters (language, sentiment, theme)
- Real-time statistics
- Multiple visualization types (pie charts, bar charts, heatmaps)
- LinkedIn-inspired design

## 💰 Cost Estimation

For 3,000 reviews:
- **Estimated Tokens**: ~450,000
- **Estimated Cost**: ~$0.13 USD
- **Breakdown**: 
  - Input tokens: ~315,000 (70%)
  - Output tokens: ~135,000 (30%)

## 🛠️ Dependencies

### Core Dependencies
- `pandas`: Data manipulation
- `openai`: GPT-4o-mini API client
- `tqdm`: Progress bars
- `datasets`: Hugging Face dataset loading
- `huggingface_hub`: Authentication

### Dashboard Dependencies
- `streamlit`: Web dashboard framework
- `plotly`: Interactive visualizations

### Report Generation
- `reportlab`: PDF generation
- `matplotlib`: Chart creation
- `PyPDF2`: PDF manipulation

See `requirements.txt` and `requirements_dashboard.txt` for complete lists.

## 🔒 Security & Privacy

- **No API keys in code**: All keys use environment variables
- **No sensitive data**: Raw review texts are gitignored
- **Sample data only**: Only aggregated statistics in public repository
- **Token management**: Hugging Face tokens handled securely

## 📝 License

This project is provided as-is for educational and research purposes.

## 🤝 Contributing

Contributions are welcome! Please ensure:
- No sensitive data (API keys, full review texts)
- Code follows existing style
- Documentation is updated
- Tests pass (if applicable)

## 📚 Documentation

Additional documentation:
- `README_DATASET.md`: Dataset preparation details
- `README_DASHBOARD.md`: Dashboard usage guide
- `HUGGINGFACE_SETUP.md`: Hugging Face authentication guide

## 🐛 Troubleshooting

### Common Issues

**File not found errors:**
- Ensure you're running scripts from the project root directory
- Check that `data/` directory exists
- Verify file paths in scripts match your setup

**API authentication errors:**
- Verify `OPENAI_API_KEY` is set correctly
- Check `HF_TOKEN` for Hugging Face access
- Ensure tokens are valid and have necessary permissions

**Import errors:**
- Install all dependencies: `pip install -r requirements.txt`
- Use a virtual environment to avoid conflicts
- Check Python version (3.8+ required)

## 📧 Contact

For questions or issues, please open an issue on GitHub.

---

## 🔐 Security Notice

**Important**: This repository does NOT contain:
- API keys or authentication tokens
- Raw review data or full review texts
- Personally identifiable information (PII)
- Sensitive user data

All sensitive data is excluded via `.gitignore`. When setting up locally:
1. Create your own `data/` directory
2. Set environment variables for API keys
3. Download datasets using the provided scripts

**Never commit:**
- `.env` files
- API keys in code
- Raw CSV/JSON data files
- Personal tokens or credentials

---

## 📊 Data Privacy & Ethics

### Data Handling

- **No PII Storage**: This project does not store or process personally identifiable information
- **Aggregated Results Only**: Public outputs contain only aggregated statistics
- **Source Data**: Raw review data is excluded from the repository via `.gitignore`
- **User Responsibility**: Users are responsible for complying with data protection regulations when using this tool

### Ethical Considerations

- **Review Anonymity**: Individual reviews are not traceable to specific users in public outputs
- **Fair Use**: Dataset usage complies with Hugging Face dataset terms
- **Transparency**: All analysis methods are documented and reproducible
- **Bias Awareness**: AI classification may contain biases; results should be interpreted critically

### Compliance

When using this project:
- Ensure compliance with GDPR, CCPA, or other applicable data protection laws
- Review and accept Hugging Face dataset terms of use
- Use OpenAI API in accordance with their usage policies
- Do not use for commercial purposes without proper data licensing

---

## 🙏 Acknowledgments

- **Dataset**: `mteb/amazon_reviews_multi` from Hugging Face
- **AI Model**: OpenAI GPT-4o-mini
- **Libraries**: pandas, streamlit, plotly, reportlab, matplotlib

---

## 📝 Citation

If you use this project in your research, please cite:

```bibtex
@software{amazon_review_analysis,
  title = {Exercise: Sentiment Analysis - Amazon Review Analysis},
  author = {Your Name},
  year = {2025},
  url = {https://github.com/yourusername/vicedu_ai_training_class/tree/main/exercise_sentimental_analysis}
}
```

---

## ⚠️ Disclaimer

This project is provided for educational and research purposes. The authors are not responsible for:
- Any misuse of the code or data
- Accuracy of AI-generated classifications
- Compliance with data protection regulations
- Any costs incurred from API usage

Users are responsible for:
- Obtaining necessary API keys and tokens
- Complying with all applicable laws and regulations
- Verifying the accuracy of results for their use case
- Managing API costs and usage limits
