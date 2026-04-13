#!/usr/bin/env python3
"""
개역한글 성경 텍스트 파일 → .docx 변환 스크립트
01_extract_bible.py로 추출한 66개 txt 파일을 Word 문서(.docx)로 변환

사용법:
    python3 03_convert_to_docx.py                          # 기본 경로에서 변환
    python3 03_convert_to_docx.py ~/Downloads/개역한글_2026-04-10  # 경로 지정

필요 패키지:
    pip install python-docx
"""

import os, sys, re
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def txt_to_docx(txt_path, docx_path):
    """텍스트 파일 하나를 .docx로 변환"""
    with open(txt_path, 'r', encoding='utf-8') as f:
        content = f.read()

    doc = Document()

    # 기본 스타일 설정
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Malgun Gothic'
    font.size = Pt(10)

    for line in content.split('\n'):
        stripped = line.strip()

        if not stripped:
            doc.add_paragraph('')
            continue

        # 책 제목 (===로 감싼 줄)
        if stripped.startswith('=' * 10):
            continue
        if '(개역한글)' in stripped:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(stripped)
            run.bold = True
            run.font.size = Pt(16)
            continue

        # 장 제목 (---로 감싼 줄)
        if stripped.startswith('-' * 10):
            continue
        if re.match(r'제\s*\d+\s*장', stripped):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(stripped)
            run.bold = True
            run.font.size = Pt(13)
            continue

        # 소제목 ([ ... ])
        if stripped.startswith('[') and stripped.endswith(']'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(stripped)
            run.italic = True
            run.font.size = Pt(10)
            continue

        # 절 (숫자. 텍스트)
        if re.match(r'\d{1,3}\.\s', stripped):
            p = doc.add_paragraph(stripped)
            p.paragraph_format.first_line_indent = Inches(0.2)
            continue

        # 기타 텍스트
        doc.add_paragraph(stripped)

    doc.save(docx_path)


def main():
    from datetime import date

    if len(sys.argv) > 1:
        base_dir = sys.argv[1]
    else:
        today = date.today().strftime('%Y-%m-%d')
        base_dir = os.path.expanduser(f'~/Downloads/개역한글_{today}')

    if not os.path.isdir(base_dir):
        print(f'ERROR: 폴더를 찾을 수 없습니다: {base_dir}')
        sys.exit(1)

    # docx 출력 폴더
    docx_dir = os.path.join(base_dir, 'docx_output')
    os.makedirs(docx_dir, exist_ok=True)

    # txt 파일 목록
    txt_files = sorted([f for f in os.listdir(base_dir) if f.endswith('.txt')])

    if not txt_files:
        print(f'ERROR: {base_dir}에 .txt 파일이 없습니다')
        sys.exit(1)

    print(f'입력 폴더: {base_dir}')
    print(f'출력 폴더: {docx_dir}')
    print(f'{len(txt_files)}개 파일 변환 시작...')
    print()

    success = 0
    errors = []

    for fname in txt_files:
        txt_path = os.path.join(base_dir, fname)
        docx_name = fname.replace('.txt', '.docx')
        docx_path = os.path.join(docx_dir, docx_name)

        try:
            txt_to_docx(txt_path, docx_path)
            success += 1
            print(f'  [{success}/{len(txt_files)}] {docx_name}')
        except Exception as e:
            errors.append(f'{fname}: {e}')
            print(f'  ERROR: {fname} - {e}')

    print()
    print(f'완료! {success}/{len(txt_files)}개 변환 성공')
    print(f'출력 위치: {docx_dir}')

    if errors:
        print(f'\n오류 {len(errors)}건:')
        for e in errors:
            print(f'  - {e}')


if __name__ == '__main__':
    main()
