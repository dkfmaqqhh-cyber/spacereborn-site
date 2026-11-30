#!/usr/bin/env python3
"""비슷한 글 검사: 새 글(posts/<slug>.json)이 기존 글과 너무 비슷하지 않은지 본다.
사용: python3 tools/blog/similarity_check.py tools/blog/posts/<slug>.json
- 본문 유사도: 본문·FAQ 글자를 띄어쓰기 없이 4글자 조각으로 나눠 겹치는 비율(자카드)을 잰다.
- 소제목 유사도: 지역 이름을 지운 소제목이 같은 비율을 잰다.
기준을 넘으면 '유사도 검사 실패'와 함께 종료 코드 1."""
import glob, html, json, os, re, sys

POSTS = 'tools/blog/posts'
BODY_MAX = 0.35      # 본문 4글자 조각 겹침 비율 상한
H2_MAX = 0.50        # 같은 소제목 비율 상한
REGION_WORDS = ['서울', '경기', '인천', '부산', '대구', '광주', '대전', '울산', '세종', '강원', '충북', '충남', '충청',
                '전북', '전남', '전라', '경북', '경남', '경상', '제주']

def plain(s):
    return re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', s)))

def strip_region(s, d):
    for w in REGION_WORDS + d.get('region_words', []):
        s = s.replace(w, '')
    s = re.sub(r'[가-힣]+(시|구|군)(?=\s|$)', '', s)
    return re.sub(r'[\s?·,]', '', s)

def grams(d):
    t = ''.join(plain(s['html']) for s in d['sections']) + ''.join(plain(f['q'] + f['a']) for f in d['faq'])
    t = strip_region(t, d)
    return {t[i:i + 4] for i in range(len(t) - 3)}

def h2s(d):
    return {strip_region(s['h2'], d) for s in d['sections']}

def main():
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    target = json.load(open(sys.argv[1], encoding='utf-8'))
    tg, th = grams(target), h2s(target)
    rows = []
    for p in glob.glob(f'{POSTS}/*.json'):
        d = json.load(open(p, encoding='utf-8'))
        if d['slug'] == target['slug']:
            continue
        g = grams(d)
        body = len(tg & g) / max(1, len(tg | g))
        h2 = len(th & h2s(d)) / max(1, len(th))
        rows.append((body, h2, d['slug']))
    rows.sort(reverse=True)
    for body, h2, slug in rows[:3]:
        print(f'  {slug}: 본문 {body:.2f} / 소제목 {h2:.2f}')
    bad = [r for r in rows if r[0] > BODY_MAX or r[1] > H2_MAX]
    if bad:
        for body, h2, slug in bad:
            print(f'[유사도 검사 실패] {slug} 와 너무 비슷함 (본문 {body:.2f}>{BODY_MAX} 또는 소제목 {h2:.2f}>{H2_MAX})')
        sys.exit(1)
    top = rows[0] if rows else (0, 0, '-')
    print(f'유사도 검사 통과 (가장 비슷한 글: {top[2]}, 본문 {top[0]:.2f}, 소제목 {top[1]:.2f})')

if __name__ == '__main__':
    main()
