# Dataset Preparation Instructions

## Prerequisites

1. Install dependencies:
```bash
pip install datasets pandas pyarrow tqdm
```

2. **Important**: If you encounter authentication errors (401), you may need to login to Hugging Face:
```bash
huggingface-cli login
```
Or set your token as an environment variable:
```bash
export HF_TOKEN=your_token_here
```

## Running the Script

```bash
python prepare_dataset.py
```

This will:
1. Load Amazon reviews dataset (French and English) from Hugging Face
2. Clean and sample to ~3000 rows (2100 French, 900 English)
3. Export to `data/comments_3000.csv` and `data/comments_3000.parquet`

## Output Files

- `data/comments_3000.csv` - CSV format
- `data/comments_3000.parquet` - Parquet format (more efficient)

Both files contain columns: `text`, `lang`, `rating`, `source`, `split`

