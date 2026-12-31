# day88_ex.py
# MCP ClientSession으로 원격 MCP서버에 접속하여 도구 호출

'''
192.168.11.254 (강사PC)

터미널 1 - 자신의 MCP서버 실행
python day88_server.py --host [자신의 IP주소]

터미널 2 - 상대방 MCP서버 호출
python day88_ex.py --peer [상대방 IP주소]
'''

import argparse
import asyncio # 비동기 함수 실행
import json
from ipaddress import IPv4Address
import httpx # HTTP통신 클라이언트
from mcp.client.streamable_http import streamable_http_client # HTTP기반 MCP연결
from mcp import ClientSession

# MCP Tool 호출 응답의 텍스트와 오류 여부 표시하는 함수
def show_result(result) -> None:
    print('isError: ', result.isError)
    for item in result.content:
        if item.type == 'text':
            print(item.text)

async def main(url: str):

    print('접속할 MCP서버: ', url)

    # 비동기 HTTP클라이언트
    async with httpx.AsyncClient(trust_env=False, timeout=30.0) as http_client:

        # Streamable HTTP 클라이언트
        async with streamable_http_client(
            url, http_client=http_client
        ) as (read, write, get_session_id): # 수신스트림, 송신스트림, 세션ID조회함수

            # 클라이언트 세션
            async with ClientSession(read, write) as session:

                init = await session.initialize() # 클라이언트 세션 초기화

                print('서버: ', init.serverInfo.name)
                print('프로토콜: ', init.protocolVersion)

                listed = await session.list_tools() # tools/list 요청
                print('\n[도구 목록]')
                for tool in listed.tools:
                    print(tool.name, '-', tool.description)
                    print(json.dumps(tool.inputSchema, ensure_ascii=False, indent=2))

                print('\n[덧셈 호출]')
                result = await session.call_tool('add', arguments={'a': 3, 'b': 5})
                show_result(result)

                print('\n[규정 검색]')
                result = await session.call_tool('search_policy', arguments={'keyword': '교육비'})
                show_result(result)

                print('\n[잘못된 인자 전달]')
                result = await session.call_tool('add', arguments={'a': 3}) # b 없음
                show_result(result)

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='원격지 MCP서버 호출')
    parser.add_argument('--peer', default='127.0.0.1', help='원격지 PC의 IPv4 주소')
    parser.add_argument('--port', type=int, default=8000, help='원격지 MCP서버 포트번호')
    args = parser.parse_args() # 명령행 인자로 입력받은 IP와 PORT

    peer = IPv4Address(args.peer)
    if peer.is_unspecified or peer.is_multicast:
        parser.error('원격지의 실제 IPv4 주소를 입력해 주세요.')
    if not 1 <= args.port <= 65535:
        parser.error('포트 번호는 1~65535 이내여야 합니다.')

    url = f'http://{peer}:{args.port}/mcp' # 원격지 MCP서버 엔드포인트

    asyncio.run(main(url)) # 비동기 main 실행



        























