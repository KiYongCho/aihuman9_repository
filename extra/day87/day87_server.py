# day87_server.py
# MCP 서버 : 도구 2개 서비스

# 설치 : python -m pip install mcp==1.29.0

from mcp.server.fastmcp import FastMCP # MCP 서버

mcp = FastMCP('aihuman-mcp-server') # 서버 인스턴스, 서버명

# 사내 규정
POLICIES = {
    '재택근무': '재택근무는 근무일 기준 2일 전에 신청합니다.',
    '교육비': '교육비는 연간 최대 30만원까지 지원합니다.',
    '출장': '출장 전 부서장의 승인을 받아야 합니다.'
}

@mcp.tool()
def get_policy(topic: str) -> str: # topic : 재택근무, 교육비, 출장
    '''재택근무, 교육비, 출장 중 지정한 주제의 사내 규정을 조회'''
    return POLICIES.get(topic.strip(), '해당 규정이 없습니다.')

@mcp.tool()
def add(a: int, b: int) -> int:
    '''두 정수 합 리턴'''
    return a + b


if __name__ == '__main__':
    # STDIO를 통해 MCP클라이언트에 전송하는 MCP서버 실행
    mcp.run(transport='stdio') 




















