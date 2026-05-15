import pytest

from app.services.sql_engine import enforce_safety, run_safe_query


def test_enforce_safety_allows_select():
    assert enforce_safety("SELECT * FROM table") == "SELECT * FROM table"


@pytest.mark.parametrize("sql", [
    "DELETE FROM table",
    "UPDATE table SET x=1",
    "DROP TABLE table",
    "INSERT INTO table VALUES (1)",
    "ALTER TABLE table ADD COLUMN x int",
])
def test_enforce_safety_blocks_mutations(sql):
    with pytest.raises(ValueError):
        enforce_safety(sql)


def test_run_safe_query_returns_columns_and_rows():
    class DummyCursor:
        def __init__(self):
            self.description = [("col",)]

        def execute(self, _):
            return None

        def fetchmany(self, _):
            return [(1,)]

    class DummyConn:
        def cursor(self):
            return DummyCursor()

    columns, rows = run_safe_query(DummyConn(), "SELECT 1", 10)
    assert columns == ["col"]
    assert rows == [(1,)]