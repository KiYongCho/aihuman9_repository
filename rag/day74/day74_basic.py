# day74_basic.py
# 도서관 검색

import re
from util.print_util import pp, up

records = [
    ("L1", "개관시간", "도서관 개관시간 월요일 금요일 08:00 22:00"),
    ("L2", "열람실", "열람실 좌석 예약 최대 3시간"),
    ("L3", "도서대출", "도서 대출 최대 5권"),
]

def tokens(text):
    return set(re.findall(f'[가-힣A-Za-z0-9]+', text.lower()))

def search(question):
    q = tokens(question)
    results = []
    for doc_id, title, body in records:
        score = len(q & tokens(title + ' ' + body))
        if score:
            results.append((score, doc_id, body))
    return sorted(results, key=lambda row: (-row[0], row[1]))

for question in ['열람실 예약 최대', '도서 대출 최대', '식당 메뉴']:
    pp('질문: ', question)
    pp('검색: ', search(question) or '검색 결과 없음')

up(5)













