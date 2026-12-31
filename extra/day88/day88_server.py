# day88_server.py
# FastMCP를 사용한 MCP 서버 : 원격 서버와 HTTP연결

import argparse # 명령행 인자 처리
import json
from ipaddress import IPv4Address # IPv4 주소 검사
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings # 전송 보안 설정

BASE = Path(__file__).resolve().parent

DATA_PATH = BASE / 'data' / 'policies.json'

mcp = FastMCP('day88-policy-mcp-server')

@mcp.tool()
def add(a: int, b: int) -> int:
    '''두 정수의 합을 반환'''
    return a + b

@mcp.tool()
def search_policy(keyword: str) -> str:
    '''회사 규정에서 제목 또는 본문에 키워드가 있는 항목을 검색'''
    keyword = keyword.strip()
    if not keyword:
        raise ValueError('검색어를 입력하세요.')
    policies = json.loads(DATA_PATH.read_text(encoding='utf-8')) # JSON파일 > dict
    matches = [
        policy for policy in policies
        if keyword.lower() in (policy['title'] + ' ' + policy['content']).lower()
    ]
    if not matches:
        return '일치하는 규정이 없습니다.'
    return '\n'.join(f"[{p['id']}] {p['title']}: {p['content']}" for p in matches)

def main():

    parser = argparse.ArgumentParser(description='day88 MCP 서버 실행')
    parser.add_argument('--host', default='127.0.0.1', help='내 PC의 IPv4 로컬 주소')
    parser.add_argument('--port', type=int, default=8000, help='MCP서버 포트번호')
    args = parser.parse_args() # 명령행 인자로 입력받은 IP와 PORT

    host = IPv4Address(args.host) # IPv4 주소 검증
    # IP주소가 지정되지 않았거나 멀티캐스트 주소라면
    if host.is_unspecified or host.is_multicast:
        parser.error('0.0.0.0 대신 내 PC의 실제 IPv4 주소를 입력해 주세요.')
    if not 1 <= args.port <= 65535: # 포트번호 범위 확인
        parse.error('포트 번호는 1~65535 이내의 값이어야 합니다.')

    mcp.settings.host = str(host) # MCP서버의 호스트 IP
    mcp.settings.port = args.port # MCP서버의 포트 번호
    # 전송 보안 설정
    mcp.settings.transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=True, # Host와 Origin 검증 유지
        allowed_hosts=[f'{host}:{args.port}'], # 서버 접속 허용된 호스트/포트
        allowed_origins=[f'http://{host}:{args.port}'] # 허용된 Origin
    )

    print(f'서버 주소: http://{host}:{args.port}/mcp')

    mcp.run(transport='streamable-http') # 별도의 HTTP서버로 실행 (원격지)

if __name__ == '__main__':
    main()
    

























