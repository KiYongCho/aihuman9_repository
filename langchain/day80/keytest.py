import os
from pathlib import Path
from dotenv import find_dotenv, dotenv_values, load_dotenv
from util.print_util import pp, up

# 현재 Python 실행 위치
pp(f"작업 디렉터리: {Path.cwd()}")

# python-dotenv가 검색한 .env 파일 위치
env_path = find_dotenv(usecwd=True)
pp(f".env 파일: {env_path or '찾지 못함'}")

# .env 파일에 저장된 API 키 확인
file_values = dotenv_values(env_path) if env_path else {}
file_key = file_values.get("OPENAI_API_KEY") or ""

# Python 프로세스 환경변수 확인
process_key = os.getenv("OPENAI_API_KEY", "")

pp(f".env 키 존재: {bool(file_key)}")
pp(f"프로세스 키 존재: {bool(process_key)}")
pp(f"두 키 동일: {file_key == process_key}")

# .env 파일의 설정을 우선 적용
if env_path:
    load_dotenv(env_path, override=True)

# 실제 모델 생성에 적용할 설정 확인
pp(f"API 키 끝 4자리: "
   f"{os.getenv('OPENAI_API_KEY', '')[-4:]}")
pp(f"모델: {os.getenv('OPENAI_MODEL', 'gpt-4o-mini')}")
pp(f"API URL: {os.getenv('OPENAI_BASE_URL', '기본값')}")
pp(f"API BASE: {os.getenv('OPENAI_API_BASE', '기본값')}")
pp(f"조직: {os.getenv('OPENAI_ORG_ID', '기본값')}")
pp(f"프로젝트: {os.getenv('OPENAI_PROJECT_ID', '기본값')}")