"""Tests for v.in.csv"""

import pytest


def import_csv(session, name, text):
    """Write *text* to a CSV file, import it, and return the attribute table"""
    csv_file = session.tmp_path / f"{name}.csv"
    csv_file.write_text(text)
    session.tools.v_in_csv(
        input=str(csv_file), output=name, latitude="lat", longitude="lon"
    )
    return session.tools.v_db_select(map=name, format="json").json["records"]


def test_plain_csv(session):
    """Coordinates go to new X and Y columns"""
    records = import_csv(session, "plain", "id,lat,lon\n1,35.5,-78.5\n")
    assert len(records) == 1
    assert records[0]["id"] == "1"
    assert records[0]["X"] == pytest.approx(-78.5)
    assert records[0]["Y"] == pytest.approx(35.5)


def test_cat_x_y_columns_are_kept(session):
    """Columns named cat, x, and y do not clash with the added columns (#422)"""
    records = import_csv(session, "clash", "cat,x,y,lat,lon\n10,1.5,2.5,35.5,-78.5\n")
    assert len(records) == 1
    record = records[0]
    assert record["cat"] == 1
    assert record["cat_1"] == "10"
    assert record["x"] == "1.5"
    assert record["y"] == "2.5"
    assert record["X_1"] == pytest.approx(-78.5)
    assert record["Y_1"] == pytest.approx(35.5)


def test_only_x_column(session):
    """An X column without a Y column is kept and new columns are added"""
    records = import_csv(session, "only_x", "X,lat,lon\n7,35.5,-78.5\n")
    assert records[0]["X"] == "7"
    assert records[0]["X_1"] == pytest.approx(-78.5)
    assert records[0]["Y"] == pytest.approx(35.5)


def test_existing_x_y_columns_are_replaced(session):
    """X and Y columns get the coordinates as before"""
    records = import_csv(session, "both", "X,Y,lat,lon\n7,8,35.5,-78.5\n")
    assert float(records[0]["X"]) == pytest.approx(-78.5)
    assert float(records[0]["Y"]) == pytest.approx(35.5)
