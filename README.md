# Pocketwise – Personal Expense Tracker

A responsive full-stack expense tracker built with Python Flask, SQLite, HTML, CSS and JavaScript.

## Features
- Dashboard showing monthly balance, income and expenses
- Add, edit and delete income/expense transactions
- Categories and transaction notes
- Month selector, search and filters
- Spending breakdown chart by category
- Export all transactions to CSV
- SQLite database is created automatically

## Requirements
- Python 3.9 or newer
- Internet connection for Google Fonts and Chart.js CDN (the app's core features work without the fonts; the chart requires Chart.js)

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `expense_tracker` folder.
3. Open Command Prompt or PowerShell in that folder.
4. Create a virtual environment (recommended):

   ```bash
   python -m venv venv
   ```

5. Activate it:

   ```bash
   venv\\Scripts\\activate
   ```

6. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

7. Start the application:

   ```bash
   python app.py
   ```

8. Open this address in your browser:

   `http://127.0.0.1:5000`

The `expenses.db` SQLite database will be created automatically in the project folder when the app starts. Your transactions are saved locally.

## Project structure

```text
expense_tracker/
├── app.py
├── requirements.txt
├── README.md
├── expenses.db        # created automatically on first run
├── templates/
│   └── index.html
└── static/
    └── style.css
```

## Notes
- This is a local learning/demo application, not a production financial service.
- Change `app.secret_key` in `app.py` before deploying publicly.
- Back up `expenses.db` to preserve your transaction data.
