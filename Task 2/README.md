# Task 2 — Document Classification (Politics | Business | Health)

A lightweight document classification system that predicts whether an input text belongs to **Politics**, **Business**, or **Health**.  
This task includes a reusable classifier (`classifier.py`) and a simple web UI built with **Gradio** (`ui_gradio.py`).

---

## Contents
- [Features](#features)
- [Repository Structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Data Format](#data-format)
- [How It Works](#how-it-works)
- [Running the Web UI](#running-the-web-ui)
- [Training and Model Artifacts](#training-and-model-artifacts)
- [Configuration Notes](#configuration-notes)
- [Extending to New Categories](#extending-to-new-categories)
- [Troubleshooting](#troubleshooting)
- [Academic Notes](#academic-notes)
- [License](#license)

---

## Features
- **Preprocessing**: lowercasing, tokenization, stopword removal, and lemmatization (NLTK).
- **Vectorization**: TF–IDF (1–2 grams, max 5000 features) by default; bag-of-words is available.
- **Models**: Multinomial Naive Bayes and Logistic Regression (selectable in the UI).
- **Metrics (printed during training)**: accuracy, classification report, 5-fold cross-validation scores.
- **Interactive UI**: paste text and see the predicted label plus a **percentage bar chart** of class probabilities.

---

## Repository Structure
```
Task 2/
├─ data/
│  └─ documents.json          # training dataset (see format below)
├─ models/                    # saved artifacts (created on first run)
├─ classifier.py              # training + inference pipeline
├─ ui_gradio.py               # web UI (Gradio)
├─ requirements.txt           # Task-2-only Python deps
└─ README.md
```

---

## Prerequisites
- Python **3.10+**
- Internet access on the first run to download NLTK corpora (`punkt`, `stopwords`, `wordnet`)

Install dependencies:
```bash
pip install -r requirements.txt
```

Minimal package set:
- scikit-learn, numpy, pandas, nltk
- gradio (UI), plotly (percentage bar chart)

---

## Installation
From the repository root:
```bash
cd "Task 2"
pip install -r requirements.txt
```
The first run will fetch required NLTK resources automatically.

---

## Data Format
`data/documents.json` must be a JSON object mapping **category → list of documents**, where each document has a `text` field:
```json
{
  "politics": [
    {"text": "Parliament passes the new reform bill after intense debate."},
    {"text": "Election observers report higher turnout across regions."}
  ],
  "business": [
    {"text": "Tech stocks rose after the company announced record earnings."}
  ],
  "health": [
    {"text": "Researchers report promising results from a new vaccine trial."}
  ]
}
```
Categories used in this task: `politics`, `business`, `health`.

---

## How It Works
1. **Load data** from `data/documents.json`.
2. **Preprocess** text: lowercase → remove punctuation → tokenize → remove stopwords → lemmatize.
3. **Vectorize** using TF–IDF (1–2 grams, up to 5000 features).
4. **Train** two models: Logistic Regression and Multinomial Naive Bayes.
5. **Persist** vectorizer, label encoder, and trained models into `models/`.
6. **Predict** on user input; return the predicted label and probability distribution.

---

## Running the Web UI
Start the Gradio app:
```bash
python ui_gradio.py
```
Then open the URL printed in the terminal (usually `http://127.0.0.1:7860`).

UI features:
- Paste text in the input area.
- Choose a model: `naive_bayes` (default) or `logistic_regression`.
- Click **Classify** (or enable **Auto-classify while typing**).
- View:
  - Predicted category
  - Confidence table (percentages, descending)
  - Horizontal bar chart with percentages

> If the `models/` directory is empty, the app will train first and then serve predictions.

---

## Training and Model Artifacts
Artifacts are saved in `models/`:
- `vectorizer.pkl` — fitted vectorizer (TF–IDF or count)
- `label_encoder.pkl` — fitted label encoder
- `naive_bayes_model.pkl` — trained Naive Bayes
- `logistic_regression_model.pkl` — trained Logistic Regression

Re-training occurs automatically if `vectorizer.pkl` is missing.  
To force re-training, delete the `models/` directory and run the UI again.

---

## Configuration Notes
The following are defined in `classifier.py`:

- **Vectorization**:
  - Default: `TfidfVectorizer(ngram_range=(1, 2), max_features=5000)`
  - Switch to bag-of-words by setting `vectorizer_type='count'` in `prepare_features`.

- **Preprocessing**:
  - Stopword removal: enabled
  - Lemmatization: enabled (preferred over stemming)

- **Evaluation**:
  - Train/test split: 80/20, `random_state=42`, stratified
  - Cross-validation: 5-fold, printed to console during training

---

## Extending to New Categories
1. Add a new key in `data/documents.json` with a list of texts, e.g.:
   ```json
   "technology": [
     {"text": "Chipmakers announce a new 2 nm process node for next-gen devices."}
   ]
   ```
2. Delete `models/` to force a clean re-train.
3. Run `python3 ui_gradio.py` again.

Notes:
- Ensure a **reasonable number of examples per class** to avoid bias.
- Keep class names lowercase and single words for consistency.

---

## Troubleshooting
| Symptom                                      | Cause / Fix                                                                                 |
|----------------------------------------------|----------------------------------------------------------------------------------------------|
| NLTK error: resource not found               | First run downloads `punkt`, `stopwords`, `wordnet`. Ensure internet access.                |
| UI opens but predictions are empty           | Check `data/documents.json` is valid JSON and non-empty.                                    |
| Poor accuracy                                 | Add more training examples per class; ensure texts are representative.                      |
| Extremely slow first run                      | Training happens only once (or after deleting `models/`). Subsequent runs are instant.      |
| Plot not rendering                            | Ensure `plotly` is installed (included in `requirements.txt`).                              |
| Different ports already in use                | Gradio prints the actual URL; if needed: set `server_port` inside `ui_gradio.py`.           |

---

## Academic Notes
- Preprocessing and modeling choices are intentionally simple and transparent:
  - TF–IDF bigrams with a modest feature cap,
  - classic linear classifiers,
  - clearly reported evaluation metrics during training.
- For strict evaluation, vectorization and modeling can be wrapped in a single **scikit-learn Pipeline** and cross-validated as a unit. The current layout keeps code readable for instructional purposes.

---

## License
Academic coursework. Do not redistribute without permission.
