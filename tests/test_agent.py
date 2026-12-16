import pandas as pd
import pytest
import agent

DF = pd.DataFrame({"City": ["Mumbai", "Pune", "Mumbai"], "Sales": [1, 2, 3]})

def test_retries_after_bad_sql(monkeypatch):
    replies = iter(["SELECT nope FROM data", "```sql\nSELECT city, SUM(sales) s FROM data GROUP BY city\n```"])
    monkeypatch.setattr(agent, "ask", lambda p: next(replies))
    con, df = agent.load(DF)
    _, result = agent.run(con, df, "total by city")
    assert dict(zip(result.city, result.s)) == {"Mumbai": 4, "Pune": 2}

def test_writes_are_blocked(monkeypatch):
    monkeypatch.setattr(agent, "ask", lambda p: "DROP TABLE data")
    con, df = agent.load(DF)
    with pytest.raises(Exception):
        agent.run(con, df, "drop it")
    assert con.execute("SELECT COUNT(*) FROM data").fetchone()[0] == 3

def test_duplicate_columns():
    assert agent.clean_columns(["A b", "a_b", "!"]) == ["a_b", "a_b_2", "col2"]
