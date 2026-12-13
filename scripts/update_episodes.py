"""생활의 달인 새 회차를 SBS 회차 페이지에서 찾아 episodes.json에 추가합니다.

GitHub Actions(.github/workflows/update-episodes.yml)가 매주 화요일 아침에 실행합니다.
가게 이름은 SBS 소개글에 초성으로만 나오므로, 회차 번호·방송일·제목·코너 요약만 넣고
가게는 앱의 '이 회차 가게 추가' 버튼으로 직접 채웁니다.
표준 라이브러리만 씁니다.
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EPJ = ROOT / 'episodes.json'
AMP = 'https://programs.sbs.co.kr/programTemplate/amp/vod/lifemaster/{}'
UA = {'User-Agent': 'Mozilla/5.0 (lifemaster-map episode checker)'}
CORNER = re.compile(r'(은둔식달|빵의 전쟁|빵의전쟁|달인)')


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def text_of(page):
    page = re.sub(r'(?is)<(script|style).*?</\1>', ' ', page)
    page = re.sub(r'(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>', '\n', page)
    page = re.sub(r'<[^>]+>', ' ', page)
    page = html.unescape(page)
    lines = [re.sub(r'[ \t ]+', ' ', l).strip() for l in page.split('\n')]
    return '\n'.join(l for l in lines if l)


def ids_in(page):
    found = re.findall(r'(?:lifemaster/|/vod/\d+/)(\d{11})', page)
    return sorted(set(found), key=int)


def parse_episode(page, vid):
    t = text_of(page)
    m = re.search(r'(\d{3,4})회\s*생활의 ?달인\s*(.+?)\s*방송일\s*(\d{4})\.(\d{2})\.(\d{2})', t, re.S)
    if not m:
        return None
    ep, title = int(m.group(1)), re.sub(r'\s+', ' ', m.group(2)).strip()
    d = f'{m.group(3)}-{m.group(4)}-{m.group(5)}'
    body = t[m.end():]
    body = body.split('회차별보기')[0]
    heads = []
    for line in body.split('\n'):
        line = line.strip(' -·')
        if 4 <= len(line) <= 45 and CORNER.search(line) and not line.endswith(('.', '다', '요')):
            if line not in heads:
                heads.append(line)
    desc = ' / '.join(heads[:5])[:220]
    return {'ep': ep, 'd': d, 'id': vid, 't': title[:80], 'desc': desc}


def main():
    data = json.loads(EPJ.read_text(encoding='utf-8')) if EPJ.exists() else {}
    data.setdefault('episodes', [])
    last_id = str(data.get('lastId') or '22000640857')
    known = {str(e.get('id')) for e in data['episodes']} | {last_id}
    last_ep = int(data.get('lastEp') or 0)

    page = get(AMP.format(last_id))
    cands = [i for i in ids_in(page) if int(i) > int(last_id) and i not in known]
    added = []
    for vid in cands:
        try:
            ep = parse_episode(get(AMP.format(vid)), vid)
        except Exception as exc:  # 한 회차 실패가 전체를 멈추지 않게
            print('skip', vid, exc)
            continue
        if not ep or ep['ep'] <= last_ep or any(e['ep'] == ep['ep'] for e in data['episodes']):
            continue
        data['episodes'].append(ep)
        added.append(ep)
    if added:
        data['episodes'].sort(key=lambda e: e['ep'])
        newest = max(added, key=lambda e: int(e['id']))
        data['lastId'] = newest['id']
        from datetime import date
        data['updated'] = date.today().isoformat()
        EPJ.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('added', [(e['ep'], e['d'], e['t']) for e in added] or 'none')


if __name__ == '__main__':
    sys.exit(main())
