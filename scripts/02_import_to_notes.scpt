#!/usr/bin/osascript
(*
    개역한글 성경 66권 -> macOS 메모(Notes) 앱 자동 입력 스크립트

    사전 준비:
    1. 메모 앱에서 "말씀 > 개역한글 > 개역한글_0410" 폴더를 먼저 생성
    2. ~/Downloads/개역한글_2026-04-10/ 폴더에 66개 txt 파일이 있어야 함

    사용법:
        osascript scripts/02_import_to_notes.scpt
*)

-- 설정
set basePath to "/Users/" & (do shell script "whoami") & "/Downloads/개역한글_2026-04-10/"
set targetFolderName to "개역한글_0410"

-- 성경 66권 파일명 목록
set bookFiles to {"01_창세기.txt", "02_출애굽기.txt", "03_레위기.txt", "04_민수기.txt", "05_신명기.txt", "06_여호수아.txt", "07_사사기.txt", "08_룻기.txt", "09_사무엘상.txt", "10_사무엘하.txt", "11_열왕기상.txt", "12_열왕기하.txt", "13_역대상.txt", "14_역대하.txt", "15_에스라.txt", "16_느헤미야.txt", "17_에스더.txt", "18_욥기.txt", "19_시편.txt", "20_잠언.txt", "21_전도서.txt", "22_아가.txt", "23_이사야.txt", "24_예레미야.txt", "25_예레미야애가.txt", "26_에스겔.txt", "27_다니엘.txt", "28_호세아.txt", "29_요엘.txt", "30_아모스.txt", "31_오바댜.txt", "32_요나.txt", "33_미가.txt", "34_나훔.txt", "35_하박국.txt", "36_스바냐.txt", "37_학개.txt", "38_스가랴.txt", "39_말라기.txt", "40_마태복음.txt", "41_마가복음.txt", "42_누가복음.txt", "43_요한복음.txt", "44_사도행전.txt", "45_로마서.txt", "46_고린도전서.txt", "47_고린도후서.txt", "48_갈라디아서.txt", "49_에베소서.txt", "50_빌립보서.txt", "51_골로새서.txt", "52_데살로니가전서.txt", "53_데살로니가후서.txt", "54_디모데전서.txt", "55_디모데후서.txt", "56_디도서.txt", "57_빌레몬서.txt", "58_히브리서.txt", "59_야고보서.txt", "60_베드로전서.txt", "61_베드로후서.txt", "62_요한1서.txt", "63_요한2서.txt", "64_요한3서.txt", "65_유다서.txt", "66_요한계시록.txt"}

-- 메모 앱에 입력
set successCount to 0
set errorList to {}

repeat with bookFile in bookFiles
    set filePath to basePath & bookFile
    set bookName to text 4 thru -5 of (bookFile as text)

    try
        set fileContent to read (POSIX file filePath) as <<class utf8>>
        set AppleScript's text item delimiters to linefeed
        set textLines to text items of fileContent
        set AppleScript's text item delimiters to "<br>"
        set htmlContent to textLines as text
        set AppleScript's text item delimiters to ""
        set htmlBody to "<div><b>" & bookName & "</b></div><div><br></div><div>" & htmlContent & "</div>"

        tell application "Notes"
            with timeout of 120 seconds
                set targetFolder to folder targetFolderName of folder "개역한글" of folder "말씀"
                make new note at targetFolder with properties {name:bookName, body:htmlBody}
            end timeout
        end tell

        set successCount to successCount + 1
        if successCount mod 10 = 0 then
            log "[" & successCount & "/66] 진행 중..."
        end if
    on error errMsg
        set end of errorList to bookFile & ": " & errMsg
    end try
end repeat

log "완료! " & successCount & "권 입력 성공"
return "완료: " & successCount & "/66권"
