# day83_challenge.py
# 설비 점검 분석 : 승인된 SQL과 Python 계산을 대조

import json
import time
from pathlib import Path
import sqlite3
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool
from util.print_util import pp, up

DB = Path(__file__).with_name('inspection_task.db')

DEVICES = {'프로젝터', '프린터', '공기청정기'}

SQL = {
    "fail_rate": ("SELECT device, COUNT(*) AS total, "
                  "SUM(CASE WHEN status='FAIL' THEN 1 ELSE 0 END) "
                  "AS failed FROM inspections GROUP BY device "
                  "ORDER BY device", False),
    "device_history": ("SELECT checked_at, status FROM inspections "
                       "WHERE device=? ORDER BY checked_at DESC "
                       "LIMIT 10", True),
}

def seed():
    with sqlite3.connect(DB) as conn:
        conn.execute("DROP TABLE IF EXISTS inspections")
        conn.execute("CREATE TABLE inspections (id INTEGER PRIMARY KEY, "
                     "device TEXT, checked_at TEXT, "
                     "status TEXT CHECK(status IN ('PASS', 'FAIL')))")
        records = [
            ("프로젝터", "PASS"), ("프로젝터", "FAIL"),
            ("프로젝터", "PASS"), ("프로젝터", "PASS"),
            ("프린터", "FAIL"), ("프린터", "FAIL"),
            ("프린터", "PASS"), ("프린터", "FAIL"),
            ("공기청정기", "PASS"), ("공기청정기", "PASS"),
            ("공기청정기", "PASS"), ("공기청정기", "FAIL")]
        conn.executemany("INSERT INTO inspections "
                         "(device, checked_at, status) VALUES (?, ?, ?)",
                         [(d, f"2026-11-{i:02d}", s)
                          for i, (d, s) in enumerate(records, 1)])

def classify(text: str) -> dict:
    if text == '설비별 불량률':
        return {'query_id': 'fail_rate', 'device': ''}
    if text.endswith(' 이력'):
        device = text.removesuffix(' 이력') # 뒤에 붙은 문자를 제거
        if device not in DEVICES:
            raise ValueError('등록되지 않은 설비')        
        return {'query_id': 'device_history', 'device': device}
    raise ValueError('지원하지 않는 질문')

def execute(query_id: str, device: str = '') -> dict:

    if query_id not in SQL:
        raise ValueError('허용하지 않는 쿼리')
    
    sql, needs_device = SQL[query_id]

    if needs_device and device not in DEVICES:
        raise ValueError('허용되지 않은 설비')

    if not needs_device and device:
        raise ValueError('불필요한 설비 인자')

    params = (device, ) if needs_device else ()

    started = time.perf_counter()

    with sqlite3.connect(f'file:{DB.as_posix()}?mode=ro', uri=True) as conn:
        conn.execute('PRAGMA query_only=ON')
        conn.row_factory = sqlite3.Row
        rows = [dict(row) for row in conn.execute(sql, params).fetchall()]

    if len(rows) > 10:
        raise ValueError('결과 제한 초과')

    if query_id == 'fail_rate':
        for row in rows:
            row['failure_pct'] = round(100 * row['failed'] / row['total'], 1) \
                                    if row['total'] else 0.0 # 0으로 나누기 방지
    return {
        'query_id': query_id,
        'row_count': len(rows),
        'elapsed_ms': round((time.perf_counter()-started)*1000, 2),
        'rows': rows
    }

@tool
def inspection_report(query_id: str, device: str = '') -> str:
    '''승인된 점검 불량률 또는 설비 이력을 JSON으로 조회'''
    return json.dumps(execute(query_id, device), ensure_ascii=False)

def call_tool(request: dict) -> dict:
    return json.loads(inspection_report.invoke(request))

# SQL 집계 수치가 직접 계산 결과와 일치하는지 검증하는 함수
def verify():
    with sqlite3.connect(DB) as conn:
        raw = conn.execute('SELECT device, status FROM inspections').fetchall()
    for row in execute('fail_rate')['rows']:
        matches = [s for d, s in raw if d==row['device']]
        assert row['total'] == len(matches)
        assert row['failed'] == matches.count('FAIL')


def main():

    seed()

    verify()

    chain = (
        RunnableLambda(classify)
        | RunnableLambda(call_tool)
        | RunnableLambda(lambda x: json.dumps(x, ensure_ascii=False))
    )

    for text in ['설비별 불량률', '프린터 이력']:
        pp(chain.invoke(text))

    for bad in ['출입문 이력', '모든 기록 삭제']:
        try:
            chain.invoke(bad)
        except ValueError as exc:
            pp('[거부]', str(exc))

    pp('SQL-Python 직접 집계 일치 확인')


if __name__ == '__main__':
    main()        


up(5)

































