# Setup Guide - Exercise: Sentiment Analysis

This setup guide is specific to the `exercise_sentimental_analysis` folder.

## Initial Setup

### 1. Environment Variables

Create a `.env` file in the project root (this file is gitignored):

```bash
# .env file
OPENAI_API_KEY=your_openai_api_key_here
HF_TOKEN=your_huggingface_token_here
```

**Or set them in your shell:**

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your_key_here"
export HF_TOKEN="your_token_here"
```

**Windows (CMD):**
```cmd
set OPENAI_API_KEY=your_key_here
set HF_TOKEN=your_token_here
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_key_here"
$env:HF_TOKEN="your_token_here"
```

### 2. Get API Keys

**OpenAI API Key:**
1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy and set as `OPENAI_API_KEY`

**Hugging Face Token:**
1. Go to https://huggingface.co/settings/tokens
2. Create a new token (read access is sufficient)
3. Copy and set as `HF_TOKEN`

### 3. Install Dependencies

```bash
pip install -r requirements.txt
pip install -r requirements_dashboard.txt
```

### 4. Prepare Data

```bash
python prepare_dataset.py
```

This will download and prepare the dataset in `data/comments_3000.csv`.

### 5. Run Analysis

```bash
python analyze_reviews_gpt.py
```

This will create `data/comments_analyzed.csv` with sentiment and theme classifications.

## Running the Dashboard

```bash
streamlit run dashboard.py
```

Or use the provided scripts:
- `run_dashboard.bat` (Windows)
- `run_dashboard.sh` (Linux/Mac)
- `run_dashboard_conda.bat` (Windows with Conda)

## Generating Reports

```bash
python generate_final_report.py
```

Output will be saved to `outputs/Review_Analysis_Report_final.pdf`.

