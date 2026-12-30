# day87_client.py
# MCP Client : LLM 없이 서버 연결을 확인

import asyncio
import sys
from pathlib import Path
# 표준입출력 사용하는 클라이언트
from mcp.client.stdio import stdio_client 
# 클라이언트세션, STDIO로 서버에 전송되는 파라미터
from mcp import ClientSession, StdioServerParameters

SERVER = Path(__file__).resolve().with_name('day87_server.py') # 서버 경로

async def main():

    # MCP 서버를 표준입출력 방식으로 실행하기 위한 설정
    params = StdioServerParameters( 
        command = sys.executable, # 현재 실행 중인 Python인터프리터 경로
        args = [str(SERVER)] # 실행할 MCP서버 Python파일 경로를 인자로 전달
    )

    async with stdio_client(params) as (read, write): # 표준입출력을 사용하는 클라이언트
        async with ClientSession(read, write) as session: # MCP 클라이언트 세션
            await session.initialize() # 세션 초기화
            tools = await session.list_tools() # MCP서버의 도구 목록
            for tool in tools.tools:
                print(tool.name, tool.inputSchema) # 도구명, 입력스키마 출력
            # MCP 서버의 도구 호출 후 결과 반환
            result = await session.call_tool('get_policy', {'topic': '교육비'})
            for item in result.content:
                print(getattr(item, 'text', str(item)))

if __name__ == '__main__':
    asyncio.run(main()) # 비동기 메인 함수 실행



























