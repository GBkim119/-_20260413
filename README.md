# 개역한글 성경 추출 프로젝트 (2026-04-13)

대한성서공회 웹사이트(bskorea.or.kr)에서 개역한글 성경 66권 전체(1189장)를 추출하여 텍스트 파일로 정리하고, Word 문서(.docx)로 변환한 뒤, macOS 메모 앱 입력 및 Google Drive 업로드까지 수행하는 프로젝트입니다.

## 구성

```
├── README.md                        # 이 파일
├── scripts/
│   ├── 01_extract_bible.py          # 성경 전체 추출 스크립트 (메인)
│   ├── 02_import_to_notes.scpt      # macOS 메모 앱 자동 입력 AppleScript
│   ├── 03_convert_to_docx.py        # txt → docx 변환 스크립트
│   ├── 04_upload_to_gdrive.sh       # Google Drive 업로드 (rclone)
│   └── config.py                    # 66권 목록 및 설정
├── output/
│   ├── 01_창세기.txt ~ 66_요한계시록.txt  # 66권 텍스트 파일
│   ├── 구약/                        # 구약 39권 사본
│   └── 신약/                        # 신약 27권 사본
└── docs/
    └── NOTES.md                     # 작업 중 발견한 이슈 및 해결법
```

## 전체 워크플로우

```
1. 추출 (01_extract_bible.py)
   bskorea.or.kr → 66개 .txt 파일

2. 메모 앱 입력 (02_import_to_notes.scpt)  [선택]
   .txt → macOS Notes 앱

3. DOCX 변환 (03_convert_to_docx.py)
   .txt → 66개 .docx 파일

4. Google Drive 업로드 (04_upload_to_gdrive.sh)
   .docx → Google Drive '개역한글' 폴더
```

## 사용법

### 1단계: 성경 추출

```bash
# 전체 66권 추출 (약 10~15분 소요)
python3 scripts/01_extract_bible.py

# 특정 범위만 추출 (예: 신약만)
python3 scripts/01_extract_bible.py 40 66
```

출력: `~/Downloads/개역한글_{오늘날짜}/` 에 66개 .txt 파일

### 2단계: macOS 메모 앱에 입력 (선택사항)

```bash
# 사전 준비: 메모 앱에서 '말씀 > 개역한글 > 개역한글_0410' 폴더 생성
osascript scripts/02_import_to_notes.scpt
```

### 3단계: DOCX 변환

```bash
# python-docx 패키지 필요
pip install python-docx

# 변환 실행
python3 scripts/03_convert_to_docx.py ~/Downloads/개역한글_2026-04-13
```

출력: `docx_output/` 하위에 66개 .docx 파일

### 4단계: Google Drive 업로드

```bash
# rclone 설치 및 인증 (최초 1회)
brew install rclone
rclone config   # gdrive 이름으로 Google Drive 연결

# 업로드 실행
bash scripts/04_upload_to_gdrive.sh ~/Downloads/개역한글_2026-04-13/docx_output
```

## 기술 스택

- Python 3 (urllib, ssl, re) — 웹 스크래핑
- python-docx — Word 문서 변환
- AppleScript — macOS 메모 앱 자동화
- rclone — Google Drive 업로드
- 대한성서공회 API: `https://www.bskorea.or.kr/bible/korbibReadpage.php`

## 핵심 파싱 로직

### URL 패턴
```
https://www.bskorea.or.kr/bible/korbibReadpage.php?version=HAN&book={코드}&chap={장번호}&sec=1
```

### HTML 추출 위치
```python
idx = html.find('id="tdBible1"')
start = html.find('>', idx) + 1
end = html.find('class="rightCont"', start)
```

### 절 분리 정규식
```python
# 절 번호(1~3자리) + 공백 2개 이상 패턴으로 분리
parts = re.split(r'(\d{1,3})\s{2,}', text)
```

### 헤더 제거
```python
text = re.sub(r'^개역한글.*?제\s*\d+\s*장\s*', '', text)
```

## 주의사항

1. macOS Python의 SSL 인증서 이슈로 `ssl.CERT_NONE` 설정 필요
2. 메모 앱에 텍스트 넣을 때 줄바꿈은 `<br>` HTML 태그로 변환해야 함
3. 서버 부하 방지를 위해 10장마다 0.3초 딜레이 포함
4. `<div` HTML 잔여물이 각 장 마지막에 남을 수 있어 후처리 필요
5. rclone 사용 시 중복 업로드 발생하면 `rclone dedupe --dedupe-mode newest` 로 정리

## 출력 형식

```
==================================================
  창세기 (개역한글)
==================================================

----------------------------------------
  제 1 장
----------------------------------------
  [ 천지 창조 ]

  1. 태초에 하나님이 천지를 창조하시니라

  2. 땅이 혼돈하고 공허하며 흑암이 깊음 위에 있고...
```

## Book Codes (66권)

전체 목록은 `scripts/config.py` 참조.

| 번호 | 코드 | 이름 | 장수 |
|------|------|------|------|
| 1 | gen | 창세기 | 50 |
| 2 | exo | 출애굽기 | 40 |
| ... | ... | ... | ... |
| 66 | rev | 요한계시록 | 22 |

총 1189장

## 라이선스

개인 학습 및 신앙 목적으로 제작되었습니다.
