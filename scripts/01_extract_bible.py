#!/usr/bin/env python3
"""Korean Bible (개역한글) Full Extraction - All 66 books, all chapters"""
import urllib.request, ssl, re, os, sys, time

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BOOKS = [
    (1,"gen","창세기",50),(2,"exo","출애굽기",40),(3,"lev","레위기",27),(4,"num","민수기",36),
    (5,"deu","신명기",34),(6,"jos","여호수아",24),(7,"jdg","사사기",21),(8,"rut","룻기",4),
    (9,"1sa","사무엘상",31),(10,"2sa","사무엘하",24),(11,"1ki","열왕기상",22),(12,"2ki","열왕기하",25),
    (13,"1ch","역대상",29),(14,"2ch","역대하",36),(15,"ezr","에스라",10),(16,"neh","느헤미야",13),
    (17,"est","에스더",10),(18,"job","욥기",42),(19,"psa","시편",150),(20,"pro","잠언",31),
    (21,"ecc","전도서",12),(22,"sng","아가",8),(23,"isa","이사야",66),(24,"jer","예레미야",52),
    (25,"lam","예레미야애가",5),(26,"ezk","에스겔",48),(27,"dan","다니엘",12),(28,"hos","호세아",14),
    (29,"jol","요엘",3),(30,"amo","아모스",9),(31,"oba","오바댜",1),(32,"jnh","요나",4),
    (33,"mic","미가",7),(34,"nam","나훔",3),(35,"hab","하박국",3),(36,"zep","스바냐",3),
    (37,"hag","학개",2),(38,"zec","스가랴",14),(39,"mal","말라기",4),
    (40,"mat","마태복음",28),(41,"mrk","마가복음",16),(42,"luk","누가복음",24),(43,"jhn","요한복음",21),
    (44,"act","사도행전",28),(45,"rom","로마서",16),(46,"1co","고린도전서",16),(47,"2co","고린도후서",13),
    (48,"gal","갈라디아서",6),(49,"eph","에베소서",6),(50,"php","빌립보서",4),(51,"col","골로새서",4),
    (52,"1th","데살로니가전서",5),(53,"2th","데살로니가후서",3),(54,"1ti","디모데전서",6),
    (55,"2ti","디모데후서",4),(56,"tit","디도서",3),(57,"phm","빌레몬서",1),(58,"heb","히브리서",13),
    (59,"jas","야고보서",5),(60,"1pe","베드로전서",5),(61,"2pe","베드로후서",3),
    (62,"1jn","요한1서",5),(63,"2jn","요한2서",1),(64,"3jn","요한3서",1),
    (65,"jud","유다서",1),(66,"rev","요한계시록",22)
]

BASE_URL = "https://www.bskorea.or.kr/bible/korbibReadpage.php?version=HAN&book={}&chap={}&sec=1"

def fetch_chapter(book_code, chap_num):
    """Fetch one chapter and return parsed verse list"""
    url = BASE_URL.format(book_code, chap_num)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            resp = urllib.request.urlopen(req, context=ctx, timeout=30)
            html = resp.read().decode("utf-8")
            break
        except Exception as e:
            if attempt == 2:
                return None, str(e)
            time.sleep(1)

    # Find tdBible1 div
    idx = html.find('id="tdBible1"')
    if idx == -1:
        return None, "tdBible1 not found"

    start = html.find('>', idx) + 1
    end = html.find('class="rightCont"', start)
    if end == -1:
        end = html.find('</div>', start)
    chunk = html[start:end]

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', ' ', chunk)
    # Clean up entities
    text = re.sub(r'&nbsp;', ' ', text)
    text = re.sub(r'&\w+;', '', text)
    # Clean whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    # Remove header like "개역한글 제 X 장" or "개역한글 창세기 제 1 장"
    text = re.sub(r'^개역한글.*?제\s*\d+\s*장\s*', '', text)

    # Parse verses: number + 3 spaces pattern (or 2+ spaces)
    # Split by verse numbers
    verses = []
    subtitle = ""

    # Find verse boundaries
    parts = re.split(r'(\d{1,3})\s{2,}', text)
    # parts: [subtitle, num1, text1, num2, text2, ...]

    if len(parts) >= 3:
        subtitle = parts[0].strip()
        i = 1
        while i < len(parts) - 1:
            vnum = parts[i].strip()
            vtext = parts[i+1].strip()
            verses.append((vnum, vtext))
            i += 2
    else:
        # Fallback: try single space pattern
        parts = re.split(r'(?:^|\s)(\d{1,3})\s(?=[가-힣(])', text)
        if len(parts) >= 3:
            subtitle = parts[0].strip()
            i = 1
            while i < len(parts) - 1:
                vnum = parts[i].strip()
                vtext = parts[i+1].strip()
                verses.append((vnum, vtext))
                i += 2

    return (subtitle, verses), None


def format_book(num, code, name, total_chaps, base_dir):
    """Extract and format one complete book"""
    lines = []
    lines.append('=' * 50)
    lines.append('  {} (개역한글)'.format(name))
    lines.append('=' * 50)

    errors = []
    for chap in range(1, total_chaps + 1):
        result, err = fetch_chapter(code, chap)
        if err:
            errors.append('  제{}장: {}'.format(chap, err))
            continue

        subtitle, verses = result

        lines.append('')
        lines.append('')
        lines.append('-' * 40)
        lines.append('  제 {} 장'.format(chap))
        lines.append('-' * 40)

        if subtitle:
            # Clean subtitle
            subtitle = re.sub(r'^\d+\)\s*', '', subtitle).strip()
            subtitle = re.sub(r'\s*듣기\s*', '', subtitle).strip()
            if subtitle and len(subtitle) > 1:
                lines.append('  [ {} ]'.format(subtitle))

        lines.append('')

        for vnum, vtext in verses:
            # Check if there's an embedded subtitle in the verse text
            # Sometimes subtitles appear mid-verse as Korean text before next verse
            vtext = re.sub(r'\s{3,}', ' ', vtext).strip()
            lines.append('  {}. {}'.format(vnum, vtext))
            lines.append('')

        # Small delay to be polite to the server
        if chap % 10 == 0:
            time.sleep(0.3)

    content = '\n'.join(lines) + '\n'

    # Save file
    fname = '{:02d}_{}.txt'.format(num, name)
    fpath = os.path.join(base_dir, fname)
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(content)

    # Save to subfolder
    if num <= 39:
        sub_dir = os.path.join(base_dir, '구약')
    else:
        sub_dir = os.path.join(base_dir, '신약')
    os.makedirs(sub_dir, exist_ok=True)
    with open(os.path.join(sub_dir, fname), 'w', encoding='utf-8') as f:
        f.write(content)

    return len([v for chap in range(1, total_chaps+1) for v in [1]]), errors


def main():
    base = os.path.expanduser('~/Downloads/개역한글_2026-04-10')
    os.makedirs(base, exist_ok=True)
    os.makedirs(os.path.join(base, '구약'), exist_ok=True)
    os.makedirs(os.path.join(base, '신약'), exist_ok=True)

    total_books = 0
    total_chapters = 0
    all_errors = []

    # Process range from args if provided
    start_book = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    end_book = int(sys.argv[2]) if len(sys.argv) > 2 else 66

    for num, code, name, chaps in BOOKS:
        if num < start_book or num > end_book:
            continue

        print('[{}/66] {} ({}장) 추출 중...'.format(num, name, chaps), flush=True)
        _, errors = format_book(num, code, name, chaps, base)

        total_books += 1
        total_chapters += chaps

        if errors:
            all_errors.extend(errors)
            for e in errors:
                print('  오류: {}'.format(e), flush=True)

    print('\n완료! {}권 {}장 추출'.format(total_books, total_chapters))
    if all_errors:
        print('오류 {}건:'.format(len(all_errors)))
        for e in all_errors:
            print(e)


if __name__ == '__main__':
    main()
