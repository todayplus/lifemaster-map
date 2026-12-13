"""확장앱 zip을 만듭니다: python extension/build.py

extension/dist/ 안에 두 개를 만듭니다.
- lifemaster-map-chrome-whale-<버전>.zip : 버전 기록용
- lifemaster-map-chrome-whale.zip        : 홈페이지가 거는 고정 이름
버전은 extension/manifest.json의 "version"을 따릅니다.
"""
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = ['manifest.json', 'background.js', 'icon-16.png', 'icon-32.png', 'icon-48.png', 'icon-128.png']
version = json.loads((HERE / 'manifest.json').read_text(encoding='utf-8'))['version']
dist = HERE / 'dist'
dist.mkdir(exist_ok=True)
for name in (f'lifemaster-map-chrome-whale-{version}.zip', 'lifemaster-map-chrome-whale.zip'):
    with zipfile.ZipFile(dist / name, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in FILES:
            z.write(HERE / f, f)
    print('made', dist / name)
