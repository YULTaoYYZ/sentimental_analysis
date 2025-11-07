# Exercise Scope - Sentiment Analysis

## 📍 This Repository is for `exercise_sentimental_analysis` Only

All files, documentation, and configurations in this directory are **specifically scoped** to the `exercise_sentimental_analysis` exercise project.

### Directory Structure

```
vicedu_ai_training_class/
└── exercise_sentimental_analysis/    ← THIS EXERCISE ONLY
    ├── .gitignore                   ← Scoped to this folder
    ├── README.md                    ← Exercise-specific documentation
    ├── LICENSE                      ← License for this exercise
    ├── CONTRIBUTING.md              ← Contributing guidelines for this exercise
    ├── SETUP.md                     ← Setup instructions for this exercise
    ├── GITHUB_CHECKLIST.md          ← Pre-upload checklist for this exercise
    ├── requirements.txt              ← Dependencies for this exercise
    ├── data/                         ← Exercise data (gitignored)
    ├── outputs/                     ← Exercise outputs (gitignored)
    └── *.py                          ← Exercise source code
```

### What This Means

- ✅ All `.gitignore` rules apply **only** to `exercise_sentimental_analysis/`
- ✅ All documentation refers to **this exercise** specifically
- ✅ All file paths are **relative** to `exercise_sentimental_analysis/`
- ✅ This exercise is **standalone** and can be used independently

### Important Notes

1. **Parent Repository**: This exercise is part of a larger training repository (`vicedu_ai_training_class`), but all files here are self-contained.

2. **Git Operations**: When working with git:
   - If committing from the parent directory, be careful about scope
   - If committing from this directory, all changes are exercise-specific
   - The `.gitignore` in this folder only affects this exercise

3. **Dependencies**: All `requirements*.txt` files are for this exercise only.

4. **Data Files**: The `data/` folder is gitignored - users must create their own data files locally.

### Verification

To verify you're in the correct directory:
```bash
pwd
# Should show: .../exercise_sentimental_analysis
```

All scripts assume they're run from `exercise_sentimental_analysis/` directory.

