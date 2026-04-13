# 작업 노트 및 트러블슈팅

## 알려진 이슈 및 해결법

### 1. macOS Python SSL 인증서 오류

**증상**: `ssl.SSLCertVerificationError: certificate verify failed`

**원인**: macOS에 번들된 Python의 SSL 인증서 경로 문제

**해결**:
```python
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
```

### 2. HTML `<div` 잔여물

**증상**: 각 장 마지막 절에 `<div` 또는 `<div class=...` 텍스트가 남음

**원인**: `class="rightCont"` 바로 앞의 `<div` 태그가 정규식으로 완전히 제거되지 않음

**해결**: 정규식 대신 안전한 문자열 치환 사용
```python
text = text.replace(" <div", "")
text = text.replace("<div", "")
```

**주의**: `re.sub(r'<div[^>]*>?', '', text)` 같은 탐욕적 정규식은 `<div`부터 멀리 있는 `>`까지 매칭하여 데이터를 파괴할 수 있음

### 3. 메모 앱 줄바꿈 문제

**증상**: 메모 앱에 텍스트를 넣으면 줄바꿈이 모두 사라짐

**원인**: Notes.app의 body는 HTML 기반으로, plain text `\n`은 무시됨

**해결**: `\n`을 `<br>` HTML 태그로 변환 후 body에 설정
```applescript
set AppleScript's text item delimiters to linefeed
set textLines to text items of fileContent
set AppleScript's text item delimiters to "<br>"
set htmlContent to textLines as text
```

### 4. AppleScript `read` 명령 위치

**증상**: `tell application "Notes"` 블록 안에서 `read` 실행 시 에러 -1728

**원인**: `read`는 StandardAdditions 명령으로, Notes 앱 컨텍스트에서는 사용 불가

**해결**: `read` 명령을 `tell` 블록 밖에서 실행

### 5. 절 분리 정규식 패턴

**증상**: 절이 분리되지 않고 한 줄로 이어짐

**원인**: 서버 응답에서 절 번호와 텍스트 사이 공백 개수가 일정하지 않음

**해결**: 2개 이상 공백 패턴을 먼저 시도, 실패 시 한글 시작 패턴으로 대체
```python
# 1차 시도: 숫자 + 공백 2개 이상
parts = re.split(r'(\d{1,3})\s{2,}', text)

# 2차 시도: 숫자 + 공백 + 한글 시작
parts = re.split(r'(?:^|\s)(\d{1,3})\s(?=[가-힣(])', text)
```

### 6. 헤더 제거 정규식

**증상**: "개역한글 창세기 제 1 장" 헤더가 제거되지 않음

**원인**: `\S*` 패턴이 "개역한글" 뒤의 공백+책이름을 매칭하지 못함

**해결**: `.*?` (비탐욕적 any) 패턴 사용
```python
text = re.sub(r'^개역한글.*?제\s*\d+\s*장\s*', '', text)
```

### 7. osascript 타임아웃

**증상**: 66권 전체 입력 시 중간에 타임아웃 발생

**해결**: AppleScript에 `with timeout of N seconds` 래퍼 추가
```applescript
tell application "Notes"
    with timeout of 120 seconds
        -- 작업 수행
    end timeout
end tell
```

## 출력 파일 검증 방법

```bash
# 파일 개수 확인 (66개여야 함)
ls ~/Downloads/개역한글_2026-04-10/*.txt | wc -l

# 각 파일의 장 수 확인
for f in ~/Downloads/개역한글_2026-04-10/*.txt; do
    count=$(grep -c "^  제 .* 장$" "$f")
    echo "$(basename $f): ${count}장"
done

# 전체 용량 확인 (~9.8MB 예상)
du -sh ~/Downloads/개역한글_2026-04-10/
```

### 8. Google Drive 업로드 인증 문제

**증상**: Chrome 쿠키 기반 업로드, SAPISIDHASH, 내부 API 키 등 모든 방법이 실패

**원인**: Google Drive API v3는 공식 OAuth2 Bearer 토큰만 허용. 브라우저 쿠키나 내부 SAPISIDHASH로는 외부 스크립트에서 인증 불가

**해결**: `rclone`을 사용하여 OAuth2 인증 후 업로드
```bash
# 설치
brew install rclone

# 인증 설정 (브라우저에서 Google 로그인)
rclone config
# New remote → gdrive → Storage: drive → 기본값 → OAuth 인증

# 업로드
rclone copy ./docx_output 'gdrive:개역한글/' --include '*.docx' --progress

# 중복 파일 정리 (필요시)
rclone dedupe --dedupe-mode newest 'gdrive:개역한글/'
```

**주의**: `rclone copy` 타임아웃 시 백그라운드로 실행 권장

### 9. rclone 중복 파일

**증상**: 업로드 중 타임아웃 후 재실행 시 파일이 중복됨 (예: 66개 → 94개)

**원인**: Google Drive는 같은 이름의 파일을 여러 개 허용 (파일 ID로 구분)

**해결**: `rclone dedupe --dedupe-mode newest 'gdrive:폴더명/'` 으로 최신 파일만 유지

## 재실행 시 참고사항

1. 전체 추출에 약 10~15분 소요
2. 서버 부하 방지를 위해 10장마다 0.3초 딜레이 포함
3. 네트워크 오류 시 각 장별 3회 재시도 내장
4. 메모 앱 폴더 구조를 먼저 수동으로 만들어야 함: 말씀 > 개역한글 > 개역한글_0410
5. DOCX 변환에는 `python-docx` 패키지 필요: `pip install python-docx`
6. Google Drive 업로드에는 `rclone` 필요: `brew install rclone`
