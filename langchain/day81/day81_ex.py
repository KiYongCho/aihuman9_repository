# day81_ex.py
# 문서 로딩, 분할, 메타데이터, JSONL 저장

# 설치 : python -m pip install langchain-community langchain-text-splitters pypdf

import json
from pathlib import Path
from collections import Counter
from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from util.print_util import pp, up

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data'

# Document의 텍스트 길이와 원본 식별 정보를 출력하는 함수
def show_documents(documents, title):
    pp(title)
    for idx, doc in enumerate(documents, start=1):
        pp(f'[{idx}] chars={len(doc.page_content)}')
        pp('metadata: ', doc.metadata)
        pp('preview: ', repr(doc.page_content[:105])) # repr : 문자를 그대로 출력 (공백문자 등...)

# TXT 파일 1개와 PDF 페이지들을 Document 목록으로 반환하는 함수
def load_sources():
    text_loader = TextLoader(str(DATA / '협업가이드.txt'), encoding='utf-8')
    txt_docs = text_loader.load()
    pdf_loader = PyPDFLoader(str(DATA / '협업가이드.pdf'))
    pdf_docs = pdf_loader.load()
    return txt_docs, pdf_docs

# 문서 경계와 메타데이터를 보존하며 텍스트를 분할하는 함수
def split_docs(documents, size=220, overlap=40):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = size, # 청크 사이즈
        chunk_overlap = overlap, # 청크 오버랩
        add_start_index = True, # metadata에 청크 시작인덱스 포함시킬지 여부
        separators = ['\n\n', '\n', ' '] # 구분자 목록
    )
    return splitter.split_documents(documents)

# 청크 개수, 길이 범위, 원문별 개수를 출력하는 함수
def summarize(chunks, title):
    pp(title)
    # 청크들의 문자열 길이 리스트
    lengths = [len(item.page_content) for item in chunks] 
    pp('chunks: ', len(chunks)) # 청크 수
    # 청크 문자열 길이의 최소값, 최대값, 평균
    pp('length(min/max/avg): ', min(lengths), max(lengths), round(sum(lengths)/len(lengths), 1))
    counts = Counter(Path(d.metadata.get('source', 'unknown')).name for d in chunks) # 빈도수
    pp('source별 청크 수: ', dict(counts))
    for n, chunk in enumerate(chunks[:3], start=1):
        pp(f'sample {n}: ', repr(chunk.page_content[:100]))
        pp('metadata: ', chunk.metadata)


def main():

    pp('1. Document 기본 구조')

    sample = Document(
        page_content = '계약서 검토가 필요합니다.',
        metadata = {'source': 'example', 'categoty': 'guide'}
    )

    pp('page_conent: ', sample.page_content)
    pp('source: ', sample.metadata['source'])

    txt_docs, pdf_docs = load_sources()

    show_documents(txt_docs, '2. TXT로딩')
    show_documents(pdf_docs, '3. PDF로딩')

    pp('4. 청크 크기에 따른 비교')

    for size in [120, 240]:
        for origin, docs in [('TXT', txt_docs), ('PDF', pdf_docs)]:
            chunks = split_docs(docs, size=size, overlap=30)
            summarize(chunks, f'{origin}: chunk_size={size}, overlap=30')

    pp('5. Metadata 보강 및 원문 추적')

    for doc in txt_docs + pdf_docs:
        doc.metadata['department'] = '운영지원'
        doc.metadata['doc_type'] = 'policy'

    chunks = split_docs(txt_docs + pdf_docs, size=180, overlap=30)

    for idx, chunk in enumerate(chunks, start=1):
        chunk.metadata['chunk_id'] = f'DOC-{idx:03d}' # DOC-001, DOC-002 ...

    pp('첫 청크 ID: ', chunks[0].metadata['chunk_id'])
    pp('원문 파일: ', Path(chunks[0].metadata['source']).name)
    pp('원문 문자 오프셋: ', chunks[0].metadata.get('start_index'))
    pp('첫 청크 전체 metadata: ', chunks[0].metadata)

    pp('6. JSONL로 청크 저장')

    out = BASE / 'output' / 'chunks.jsonl'
    out.parent.mkdir(parents=True, exist_ok=True)

    with out.open('w', encoding='utf-8') as f:
        for chunk in chunks:
            f.write(json.dumps(
                {'text': chunk.page_content, 'metadata': chunk.metadata},
                ensure_ascii=False
            ) + '\n')

    pp('저장 경로: ', out)
    pp('저장 건수: ', len(chunks))


if __name__ == '__main__':
    main()    


up(5)




































