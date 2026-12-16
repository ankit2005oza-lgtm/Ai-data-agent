import pandas as pd
import streamlit as st
import agent
import ui

st.set_page_config(page_title="AI Data Analysis Agent", page_icon="📊", layout="wide")
ui.header("📊 AI Data Analysis Agent", "Ask your data questions in plain English and get tables, charts and insights.",
          [("Natural language", "No SQL needed. Just type your question."),
           ("Self-correcting", "Failed queries are sent back to the model and retried."),
           ("Read-only", "Generated SQL cannot modify your data.")])

with st.sidebar:
    file = st.file_uploader("CSV file", type="csv")
    use_sample = st.checkbox("Use sample data", value=not file)

if not file and not use_sample:
    st.info("Upload a CSV to begin.")
    st.stop()

try:
    raw = pd.read_csv(file if file else "sample.csv")
    con, df = agent.load(raw)
except Exception as e:
    st.error(f"Could not read this file: {e}")
    st.stop()

if {"sales", "month", "city"} <= set(df.columns):
    a, b, c = st.columns(3)
    a.metric("Total sales", f"Rs {df.sales.sum() / 1e5:,.1f} L")
    b.metric("Orders", f"{len(df):,}")
    c.metric("Average order", f"Rs {df.sales.mean():,.0f}")
    left, right = st.columns(2)
    left.markdown("**Monthly sales**")
    left.area_chart(df.groupby("month").sales.sum())
    right.markdown("**Sales by city**")
    right.bar_chart(df.groupby("city").sales.sum())
else:
    a, b, c = st.columns(3)
    a.metric("Rows", f"{len(df):,}")
    b.metric("Columns", len(df.columns))
    c.metric("Missing values", int(df.isna().sum().sum()))
with st.expander("Data preview and summary"):
    st.dataframe(df.head(20))
    st.dataframe(df.describe(include="all").astype(str))

if use_sample and not file:
    st.caption("Try an example:")
    for col, text in zip(st.columns(3), ["Total sales by city", "Monthly sales trend", "Top 5 products by sales"]):
        if col.button(text):
            st.session_state.question = text

with st.form("ask"):
    question = st.text_input("Your question", key="question", placeholder="Total sales by city")
    submitted = st.form_submit_button("Analyze")

source = file.name if file else "sample"
if st.session_state.get("source") != source:
    st.session_state.update(source=source, history=[])

if submitted and question:
    try:
        with st.spinner("Analyzing..."):
            sql, result = agent.run(con, df, question)
            note = "" if result.empty else agent.insight(question, result)
        st.session_state.history.insert(0, (question, sql, result, note))
    except Exception as e:
        st.error(str(e))

history = st.session_state.history
if history:
    asked, sql, result, note = history[0]
    st.subheader(asked)
    st.code(sql, language="sql")
    st.dataframe(result)
    numbers = result.select_dtypes("number").columns
    labels = [col for col in result.columns if col not in numbers]
    if len(result) > 1 and len(numbers) and labels:
        kind = st.radio("Chart type", ["Bar", "Line", "Area"], horizontal=True)
        {"Bar": st.bar_chart, "Line": st.line_chart, "Area": st.area_chart}[kind](result, x=labels[0], y=numbers[0])
    st.download_button("Download result", result.to_csv(index=False), "result.csv")
    if note:
        st.success(note)
    else:
        st.info("The query returned no rows.")

if len(history) > 1:
    with st.expander("Previous questions"):
        for asked, sql, _, note in history[1:]:
            st.markdown(f"**{asked}**")
            st.code(sql, language="sql")

ui.footer("Python · Streamlit · pandas · SQLite · Gemini API")
