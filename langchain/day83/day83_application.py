# day83_application.py
# 체육시설 예약 현황

from pathlib import Path
import sqlite3
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from util.print_util import pp, up

DB = Path(__file__).with_name('facility_task.db')

SQL = {
    "facility": "SELECT facility, COUNT(*) AS count FROM reservations "
                "GROUP BY facility ORDER BY facility",
    "month": "SELECT substr(booked_at, 1, 7) AS month, "
             "COUNT(*) AS count FROM reservations "
             "GROUP BY substr(booked_at, 1, 7) ORDER BY month",
}

def seed():
    with sqlite3.connect(DB) as conn:
        conn.execute("DROP TABLE IF EXISTS reservations")
        conn.execute("CREATE TABLE reservations (id INTEGER PRIMARY KEY, "
                     "facility TEXT, booked_at TEXT, people INTEGER)")
        data = [("체육관", "2026-09-01", 5),
                ("수영장", "2026-09-02", 3),
                ("체육관", "2026-09-03", 7),
                ("테니스장", "2026-09-05", 2),
                ("수영장", "2026-10-01", 4),
                ("수영장", "2026-10-06", 2),
                ("체육관", "2026-10-08", 8),
                ("테니스장", "2026-10-10", 2),
                ("체육관", "2026-10-11", 5)]
        conn.executemany("INSERT INTO reservations "
                         "(facility, booked_at, people) VALUES (?, ?, ?)", data)

def classify(question: str) -> str:
    if question == '시설별 예약':
        return 'facility'
    if question == '월별 예약':
        return 'month'
    raise ValueError('허용하지 않는 질문')

@tool
def reservation_report(query_id: str) -> list[dict]:
    '''승인된 예약 건수 집계 SQL만 읽기 전용으로 실행'''
    if query_id not in SQL:
        raise ValueError('승인되지 않은 쿼리')
    with sqlite3.connect(f'file:{DB.as_posix()}?mode=ro', uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(SQL[query_id])]

def lookup(query_id: str) -> list[dict]:
    return reservation_report.invoke({'query_id': query_id})

def format_rows(rows: list[dict]) -> str:
    return ' / '.join(str(row) for row in rows)


def main():

    seed()

    chain = (
        RunnableLambda(classify)
        | RunnableLambda(lookup)
        | RunnableLambda(format_rows)
    )

    for question in ['시설별 예약', '월별 예약']:
        pp(question, chain.invoke(question))
        assert sum(row['count'] for row in lookup(classify(question))) == 9

    try:
        chain.invoke('예약 삭제')
    except ValueError as exc:
        pp('[정상 거부]', exc)


if __name__ == '__main__':
    main()


up(5)






















