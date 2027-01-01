"""读取“持续更新”里各仓库的 star 数，有变化才重画图片卡：python3 assets/stars.py [用户名]（只用标准库）"""
import json, os, sys, urllib.request
from build import OUT
from cards import SHOTS, UI, shot

def stars(user, repo):
    head = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github+json'}
    if os.environ.get('GITHUB_TOKEN'):
        head['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    req = urllib.request.Request(f'https://api.github.com/repos/{user}/{repo}', headers=head)
    return json.load(urllib.request.urlopen(req, timeout=30))['stargazers_count']

if __name__ == '__main__':
    user, file = (sys.argv[1:] or ['Jinkra'])[0], OUT / 'src' / 'stars.json'
    old = json.loads(file.read_text()) if file.exists() else {}
    new = {repo: stars(user, repo) for *_, repo in SHOTS}
    print(new)
    if new != old:
        file.write_text(json.dumps(new, indent=1) + '\n')
        for mode in UI:
            for a in SHOTS:
                shot(*a, mode)
