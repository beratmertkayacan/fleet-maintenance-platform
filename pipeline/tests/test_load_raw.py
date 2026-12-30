import os

import psycopg
import pytest

from load_raw import load_file

pytestmark = pytest.mark.skipif("DATABASE_URL" not in os.environ, reason="DATABASE_URL yok")

# Uydurma, küçük bir FAA dosyası. Gerçeğinde 76 sütun var, test için üçü yeter.
COLUMN_NAMES = "OperatorControlNumber,AircraftSerialNumber,Discrepancy\n"
CRACK_REPORT = "RAPOR1,00123,CRACK\n"
DENT_REPORT = "RAPOR2,,DENT\n"  # Seri numarası boş.


@pytest.fixture
def conn():
    # Test bitince her şey geri alınır, veritabanında iz kalmaz.
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        with connection.transaction(force_rollback=True):
            yield connection


@pytest.fixture
def csv_file(tmp_path):
    return tmp_path / "test.csv"


def rows_in_table(conn):
    return conn.execute(
        "select operatorcontrolnumber, aircraftserialnumber, discrepancy"
        " from raw.sdr_report where source_file = 'test.csv' order by 1"
    ).fetchall()


def test_loading_twice_does_not_duplicate(conn, csv_file):
    csv_file.write_text(COLUMN_NAMES + CRACK_REPORT + DENT_REPORT)

    load_file(conn, csv_file)
    load_file(conn, csv_file)

    assert rows_in_table(conn) == [("RAPOR1", "00123", "CRACK"), ("RAPOR2", None, "DENT")]


def test_empty_file_keeps_old_rows(conn, csv_file):
    csv_file.write_text(COLUMN_NAMES + CRACK_REPORT)
    load_file(conn, csv_file)

    csv_file.write_text(COLUMN_NAMES)
    with pytest.raises(ValueError):
        load_file(conn, csv_file)

    assert rows_in_table(conn) == [("RAPOR1", "00123", "CRACK")]


def test_broken_file_keeps_old_rows(conn, csv_file):
    csv_file.write_text(COLUMN_NAMES + CRACK_REPORT)
    load_file(conn, csv_file)

    csv_file.write_text(COLUMN_NAMES + "RAPOR9,yarım satır\n")
    with pytest.raises(psycopg.Error):
        load_file(conn, csv_file)

    assert rows_in_table(conn) == [("RAPOR1", "00123", "CRACK")]
