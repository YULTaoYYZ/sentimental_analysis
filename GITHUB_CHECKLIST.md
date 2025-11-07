# GitHub Upload Checklist - Exercise: Sentiment Analysis

Use this checklist before uploading the `exercise_sentimental_analysis` folder to GitHub to ensure no sensitive data is included.

**Scope**: This checklist applies only to the `exercise_sentimental_analysis` directory.

## ✅ Pre-Upload Checklist

### Files to Keep
- [x] All Python source code (`.py` files)
- [x] `README.md` with project documentation
- [x] `LICENSE` file
- [x] `CONTRIBUTING.md` (if applicable)
- [x] `SETUP.md` or installation instructions
- [x] `requirements.txt` and dependency files
- [x] `.gitignore` file
- [x] Sample output PDF (aggregated data only)
- [x] Documentation files (`.md` files)

### Files to Remove/Exclude
- [ ] Any `.env` files or environment variable files
- [ ] API keys or tokens in code (check all `.py` files)
- [ ] Raw data files: `data/*.csv`, `data/*.json`, `data/*.parquet`
- [ ] Full review texts or PII
- [ ] `__pycache__/` directories
- [ ] `.ipynb_checkpoints/` directories
- [ ] `.DS_Store` files (macOS)
- [ ] `nul` or temporary files
- [ ] Local configuration files
- [ ] Personal notes or TODO files

### Security Checks
- [ ] Search codebase for hardcoded API keys: `grep -r "api_key\|API_KEY\|token\|password" --include="*.py"`
- [ ] Verify `.gitignore` excludes sensitive files
- [ ] Check that all API keys use environment variables
- [ ] Ensure no credentials in commit history (use `git log` to check)
- [ ] Review all files in `data/` directory
- [ ] Check `outputs/` for any sensitive information

### Documentation
- [ ] README.md is complete and accurate
- [ ] Installation instructions are clear
- [ ] Environment variable setup is documented
- [ ] License is specified
- [ ] Contributing guidelines (if open source)

### Code Quality
- [ ] Code is properly commented
- [ ] No debug print statements with sensitive data
- [ ] Error messages don't expose sensitive information
- [ ] File paths are relative, not absolute
- [ ] No hardcoded user-specific paths

## 🔍 Verification Commands

Run these commands to verify your repository is safe:

```bash
# Check for API keys in code
grep -r "api_key\|API_KEY\|token\|password" --include="*.py" .

# Check for .env files
find . -name ".env*" -o -name "*.env"

# Check for data files
find data/ -type f -name "*.csv" -o -name "*.json" -o -name "*.parquet"

# Check git status
git status

# Review what will be committed
git diff --cached
```

## 📤 Final Steps

1. **Review `.gitignore`**: Ensure all sensitive files are listed
2. **Test locally**: Clone to a temp directory and verify it works
3. **Check file sizes**: Ensure no large binary files are included
4. **Review commit history**: Use `git log` to check for sensitive data in history
5. **Create sample data**: If needed, create anonymized sample files
6. **Update README**: Ensure all instructions are accurate

## 🚨 If You Find Sensitive Data

If you discover sensitive data that was already committed:

1. **Remove from history** (if not yet pushed):
   ```bash
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch path/to/sensitive/file" \
     --prune-empty --tag-name-filter cat -- --all
   ```

2. **Or use BFG Repo-Cleaner** (for already pushed repos):
   ```bash
   bfg --delete-files sensitive_file.csv
   ```

3. **Rotate credentials**: Change any exposed API keys or tokens immediately

4. **Add to .gitignore**: Ensure the file type is now ignored

## ✅ Ready to Upload

Once all checks pass:
- [ ] All sensitive files are excluded
- [ ] `.gitignore` is comprehensive
- [ ] Documentation is complete
- [ ] Code is clean and commented
- [ ] No hardcoded credentials
- [ ] Sample outputs only (no raw data)

You're ready to push to GitHub! 🎉

