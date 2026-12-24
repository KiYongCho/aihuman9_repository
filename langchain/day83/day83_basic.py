# day83_basic.py
# 도서관 대출 통계 도구

from pathlib import Path
import sqlite3
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from util.print_util import pp, up

DB = Path(__file__).with_name('library_task.db')

def seed():
    """도서 목록과 대출 이력은 모두 가상의 자료입니다."""
    with sqlite3.connect(DB) as conn:
        conn.executescript("DROP TABLE IF EXISTS loans; "
                           "DROP TABLE IF EXISTS books; "
                           "CREATE TABLE books (book_id INTEGER PRIMARY KEY, "
                           "category TEXT, title TEXT); "
                           "CREATE TABLE loans (loan_id INTEGER PRIMARY KEY, "
                           "book_id INTEGER, loan_date TEXT);")
        conn.executemany("INSERT INTO books VALUES (?, ?, ?)", [
            (1, "과학", "별"), (2, "과학", "지구"),
            (3, "문학", "산책"), (4, "문학", "편지"),
            (5, "역사", "유적")])
        conn.executemany("INSERT INTO loans VALUES (?, ?, ?)", [
            (i, b, "2026-11-01")
            for i, b in enumerate([1, 1, 2, 3, 3, 4, 5, 5], 1)])

def query(query_id: str) -> list[dict]:
    if query_id != 'category_loans':
        raise ValueError('승인되지 않은 요청')
    sql = (
        "SELECT b.category, COUNT(*) AS loans "
        "FROM loans l "
        "JOIN books b ON l.book_id = b.book_id "
        "GROUP BY b.category "
        "ORDER BY b.category "
    )
    with sqlite3.connect(f'file:{DB.as_posix()}?mode=ro', uri=True) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql)]

@tool
def library_report(query_id: str) -> str:
    '''승인된 도서관 대출 집계 결과를 텍스트로 반환'''
    return str(query(query_id))


def main():

    seed()

    pp('[대출 집계]', library_report.invoke({'query_id': 'category_loans'}))

    assert sum(row['loans'] for row in query('category_loans')) == 8

    try:
        query('delete_all')
    except ValueError as exc:
        pp('[거부 확인]', exc)


if __name__ == '__main__':
    main()


up(5)



























