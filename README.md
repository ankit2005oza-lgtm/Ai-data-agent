# AI Data Analysis Agent

![Screenshot](docs/screenshot.png)
Ask questions about a CSV in plain English.

**Flow:** CSV -> SQLite -> LLM writes SQL -> query runs read-only (errors are sent back for a retry) -> table, chart, insight.

**Stack:** Python, Streamlit, pandas, SQLite, Gemini API

## Run
    pip install -r requirements.txt
    streamlit run app.py

## API key
Get a free key at https://aistudio.google.com/apikey and set it before running:

    export GEMINI_API_KEY="your-key"       # Mac/Linux
    $env:GEMINI_API_KEY="your-key"         # Windows PowerShell

On Streamlit Community Cloud add it under Secrets. Never commit the key.

## Tests
    pytest

## Local key file
Copy `.env.example` to `.env` and put your key in it. `.env` must never be uploaded.
