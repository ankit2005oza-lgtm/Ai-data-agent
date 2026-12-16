"""Question -> SQL -> result, with self-correction and a read-only guard."""
import re
import sqlite3
import pandas as pd
from gemini import ask

def clean_columns(columns):
    names = []
    for i, c in enumerate(columns):
        base = re.sub(r"\W+", "_", str(c)).strip("_").lower() or f"col{i}"
        name, n = base, 2
        while name in names:
            name, n = f"{base}_{n}", n + 1
        names.append(name)
    return names

def _read_only(action, *_):
    allowed = (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION)
    return sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY

def load(df):
    df = df.copy()
    df.columns = clean_columns(df.columns)
    con = sqlite3.connect(":memory:")
    df.to_sql("data", con, index=False)
    con.set_authorizer(_read_only)
    return con, df

def run(con, df, question, retries=2):
    """Returns (sql, result). If SQL fails, the error is sent back to the model."""
    schema = ", ".join(f"{c} ({t})" for c, t in df.dtypes.astype(str).items())
    prompt = (f"Table data has columns: {schema}.\nSample rows:\n{df.head(3).to_csv(index=False)}\n"
              f"Write one SQLite SELECT query answering: {question}\nReturn only SQL.")
    for attempt in range(retries + 1):
        sql = re.sub(r"^```(?:sql|sqlite)?|```$", "", ask(prompt).strip()).strip()
        try:
            return sql, pd.read_sql_query(sql, con)
        except Exception as e:
            if attempt == retries:
                raise
            prompt += f"\n\nThis query failed:\n{sql}\nError: {e}\nReturn a corrected query only."

def insight(question, result):
    return ask(f"Question: {question}\nResult:\n{result.head(30).to_csv(index=False)}\n"
               "Give a short insight in 2 lines, using only these numbers.")
