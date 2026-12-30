"""FAA arıza dosyalarını raw.sdr_report tablosuna yükler.

DATABASE_URL=postgresql://postgres@localhost:5433/fleet uv run python pipeline/load_raw.py data/SDR-*.csv
"""

import csv
import os
import sys
from pathlib import Path

import psycopg
from psycopg import sql


def load_file(conn: psycopg.Connection, path: Path) -> int:
    """Dosyanın eski satırlarını siler, yenilerini yükler. Hata olursa eski satırlar kalır."""
    with path.open(encoding="utf-8", newline="") as file, conn.transaction():
        reader = csv.reader(file)
        # PostgreSQL sütun adlarını küçük harfle saklar.
        columns = [name.lower() for name in next(reader)] + ["source_file"]
        copy_command = sql.SQL("copy raw.sdr_report ({}) from stdin").format(
            sql.SQL(", ").join(map(sql.Identifier, columns))
        )

        # Aynı anda iki yükleme çalışırsa ikincisi bekler, yoksa kayıtlar çoğalır.
        conn.execute("lock table raw.sdr_report in share row exclusive mode")
        conn.execute("delete from raw.sdr_report where source_file = %s", [path.name])

        count = 0
        with conn.cursor().copy(copy_command) as copy:
            for row in reader:
                values = [value or None for value in row]  # Boş metin yerine NULL.
                copy.write_row(values + [path.name])
                count += 1

        # Boş inen dosya eldeki veriyi silmesin: hata, silmeyi de geri alır.
        if count == 0:
            raise ValueError(f"{path.name} içinde kayıt yok")
        return count


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Kullanım: load_raw.py dosya.csv [dosya.csv ...]")
    # autocommit: her dosya kendi transaction'ında kaydedilir.
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        for name in sys.argv[1:]:
            path = Path(name)
            print(f"{path.name}: {load_file(conn, path)} kayıt")
