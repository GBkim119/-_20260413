#!/bin/bash
#
# 개역한글 성경 .docx 파일 → Google Drive 업로드 스크립트
# rclone을 사용하여 66개 .docx 파일을 Google Drive에 업로드
#
# 사전 준비:
#   1. rclone 설치: brew install rclone
#   2. Google Drive 인증: rclone config
#      - New remote → 이름: gdrive → Storage: drive → 기본값 진행 → OAuth 인증
#   3. docx 파일이 준비되어 있어야 함 (03_convert_to_docx.py 실행 완료)
#
# 사용법:
#   bash scripts/04_upload_to_gdrive.sh                                    # 기본 경로
#   bash scripts/04_upload_to_gdrive.sh ~/Documents/개역한글다운_20260410/docx_output  # 경로 지정
#
# rclone 설정 예시 (~/.config/rclone/rclone.conf):
#   [gdrive]
#   type = drive
#   scope = drive
#   token = {...}
#

set -e

# 설정
REMOTE_NAME="gdrive"
REMOTE_FOLDER="개역한글"
TODAY=$(date +%Y-%m-%d)

# 입력 경로
if [ -n "$1" ]; then
    DOCX_DIR="$1"
else
    DOCX_DIR="$HOME/Downloads/개역한글_${TODAY}/docx_output"
fi

# 검증
if [ ! -d "$DOCX_DIR" ]; then
    echo "ERROR: 폴더를 찾을 수 없습니다: $DOCX_DIR"
    exit 1
fi

FILE_COUNT=$(ls "$DOCX_DIR"/*.docx 2>/dev/null | wc -l | tr -d ' ')
if [ "$FILE_COUNT" -eq 0 ]; then
    echo "ERROR: .docx 파일이 없습니다: $DOCX_DIR"
    exit 1
fi

# rclone 확인
if ! command -v rclone &>/dev/null; then
    echo "ERROR: rclone이 설치되어 있지 않습니다"
    echo "설치: brew install rclone"
    exit 1
fi

# rclone remote 확인
if ! rclone listremotes | grep -q "^${REMOTE_NAME}:"; then
    echo "ERROR: rclone remote '${REMOTE_NAME}'이 설정되어 있지 않습니다"
    echo "설정: rclone config"
    exit 1
fi

echo "=========================================="
echo "  개역한글 성경 Google Drive 업로드"
echo "=========================================="
echo "입력: $DOCX_DIR"
echo "대상: ${REMOTE_NAME}:${REMOTE_FOLDER}/"
echo "파일: ${FILE_COUNT}개 .docx"
echo ""

# 업로드
echo "업로드 시작..."
rclone copy "$DOCX_DIR" "${REMOTE_NAME}:${REMOTE_FOLDER}/" \
    --include "*.docx" \
    --progress \
    --transfers 4 \
    --checkers 8

# 검증
echo ""
echo "업로드 검증 중..."
REMOTE_COUNT=$(rclone ls "${REMOTE_NAME}:${REMOTE_FOLDER}/" | grep -c '\.docx$' || true)

echo ""
echo "=========================================="
echo "  결과"
echo "=========================================="
echo "로컬: ${FILE_COUNT}개"
echo "드라이브: ${REMOTE_COUNT}개"

if [ "$REMOTE_COUNT" -eq "$FILE_COUNT" ]; then
    echo "✓ 모든 파일 업로드 완료!"
else
    echo "⚠ 파일 수가 일치하지 않습니다. 중복 파일 정리가 필요할 수 있습니다."
    echo "중복 정리: rclone dedupe --dedupe-mode newest '${REMOTE_NAME}:${REMOTE_FOLDER}/'"
fi
