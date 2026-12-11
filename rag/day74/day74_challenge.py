# day74_challenge.py
# 여행 안내 검색 평가

import re
from util.print_util import pp, up

documents = [
    ("T1", "기차 플랫폼", "기차 출발 플랫폼은 3번입니다."),
    ("T2", "수하물 보관", "수하물 보관은 안내데스크에서 신청합니다."),
    ("T3", "셔틀버스 간격", "셔틀버스 운행 간격은 20분입니다.")
]

tests = [
    ("기차 플랫폼", "T1"), 
    ("수하물 보관", "T2"),
    ("셔틀버스 간격", "T3"), 
    ("식사 메뉴", None)
]

def words(text):
    return set(re.findall(f'[가-힣A-Za-z0-9]+', text.lower()))

def predict(question):
    scored = []
    for doc_id, title, content in documents:
        score = len(words(question) & words(title))
        if score:
            scored.append((score, doc_id))
    if not scored:
        return None
    return sorted(scored, key=lambda row: (-row[0], row[1]))[0][1]

correct = 0

for question, expected in tests:
    predicted = predict(question)
    passed = predicted == expected
    correct += int(passed)
    pp(question, '예측: ', predicted, ', 기대: ', expected, '통과: ', passed)

pp('정확: ', correct, ', 오류: ', len(tests) - correct)
pp('한계: 동의어 미인식, 문맥 파악 어려움, 일반 단어의 과도한 일치')

up(5)
















