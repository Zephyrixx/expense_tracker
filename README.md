# AI Smart Expense & Income Tracker

A lightweight Streamlit app to track expenses and income, visualize spending by category, compare months, and get simple spending suggestions. The app can optionally use Gemini (Google Generative AI) to automatically categorize transactions and detect income sources when an API key is provided.

## Features

- Add and persist transactions (expenses and income) in `expense_data.csv`.
- Visualize expense breakdown by category (bar and pie charts).
- Monthly summary: total income, total expense, balance, and budget status.
- Compare category spending with the previous month and show percent changes.
- Simple spending suggestions (e.g., when over budget or highest spending category).
- Optional AI-assisted categorization and income-source detection using Gemini (set `API_KEY`).

## Repository Structure

- `app.py` - Main Streamlit application.
- `expense_data.csv` - Persistent storage for transactions (created automatically if missing).
- `expenses.csv` - (Included in workspace; not required by the app but may contain example data.)
- `README.md` - This file.
- `requirements.txt` - Python dependencies for easy install.

## Prerequisites

- Python 3.9+ recommended
- macOS (instructions below use zsh)

## Install

1. Create and activate a virtual environment (optional, recommended):

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies from `requirements.txt`:

   ```bash
   pip install -r requirements.txt
   ```

   The `requirements.txt` includes `streamlit`, `pandas`, and `matplotlib`. It also lists `google-generativeai` as optional; if you don't plan to use AI features you can skip installing it.

   - If you want Gemini-based AI categorization, also install the official client and set the `API_KEY` environment variable:

   ```bash
   pip install google-generativeai
   export API_KEY="your_gemini_api_key_here"
   ```

   (On macOS using `zsh`, you can add the `export` line to your `~/.zshrc` to persist it.)

## Run the app

From the project root (where `app.py` is located):

```bash
streamlit run app.py
```

The app will open in your browser (usually at `http://localhost:8501`).

## Using the App

- Use the sidebar to add transactions: amount, description, date, and type (Expense or Income).
- The app will automatically attempt to categorize expenses and detect income sources using simple keyword rules. If `API_KEY` is set and the Gemini client is available, it will call the model for better classification.
- The main view shows the current month’s transactions, summary metrics (income/expense/balance), category charts, previous-month comparison, and spending suggestions.
- Transactions are persisted to `expense_data.csv` in the same folder as `app.py`.

## Data and Privacy

All transaction data is stored locally in `expense_data.csv`. If you enable AI features by setting `API_KEY`, transaction descriptions may be sent to the Gemini endpoint for classification — do not enable this if your data must remain strictly local.

## Troubleshooting

- If the app reports AI features are unavailable, confirm `API_KEY` is set and `google-generativeai` is installed.
- If charts do not appear, ensure there are expense rows for the selected month.
- If `expense_data.csv` is not created automatically, make sure the running user has write permission in the project directory.

## Contributing

Small improvements and bug fixes are welcome. Open an issue or submit a PR.

## License

This project is provided "as-is" without warranty. Use and modify freely.

---

Created for local personal expense tracking — simple, privacy-conscious, and easy to run.
