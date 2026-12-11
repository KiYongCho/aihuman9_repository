# day74_application.py
# IT 헬프데스크 근거 응답

import re
from util.print_util import pp, up

knowledge = [
    ("H1", "비밀번호 초기화", "비밀번호 초기화는 셀프서비스 포털에서 합니다."),
    ("H2", "VPN 접속", "VPN 접속은 보안팀 승인이 필요합니다."),
    ("H3", "장비 수리", "장비 수리는 헬프데스크에 접수합니다.")
]

def terms(text):
    return set(re.findall(f'[가-힣A-Za-z0-9]+', text.lower()))

def respond(question):
    q = terms(question)
    scored = []
    for doc_id, title, text in knowledge:
        score = len(q & terms(title))
        if score:
            scored.append((score, doc_id, text))
    if not scored:
        return '자료 없음'
    score, doc_id, text = sorted(scored, key=lambda x: (-x[0], x[1]))[0]
    return f'{text} [근거: {doc_id}]'

for question in ['비밀번호 초기화', 'VPN 접속', '급여 명세서']:
    pp(question, ' => ', respond(question))

up(5)












