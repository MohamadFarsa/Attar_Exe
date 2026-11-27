"""دانلود آخرین data.json و همه‌ی فایل‌های assets از سایت منتشرشده، قبل از ساخت APK"""
import json, os, re, sys, urllib.parse, urllib.request

site = os.environ.get('SITE', '').strip().rstrip('/')
if not site.startswith('https://') or 'REPO_NAME_HERE' in site:
    print('site.txt تنظیم نشده؛ این مرحله رد شد.')
    sys.exit(0)

m = re.match(r'https://([^./]+)\.github\.io(?:/([^/]+))?', site)
if not m:
    print('آدرس سایت باید به شکل https://USER.github.io/REPO باشد.')
    sys.exit(0)
owner, repo = m.group(1), m.group(2) or (m.group(1) + '.github.io')


def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {'User-Agent': 'atar-build'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(rel):
    url = site + '/' + urllib.parse.quote(rel)
    try:
        data = get(url)
    except Exception as e:
        print('نشد:', rel, e)
        return False
    os.makedirs(os.path.dirname('www/' + rel) or '.', exist_ok=True)
    open('www/' + rel, 'wb').write(data)
    print('ok:', rel, len(data))
    return True


save('data.json')

paths = set()
try:
    h = {'User-Agent': 'atar-build', 'Accept': 'application/vnd.github+json'}
    if os.environ.get('GH_TOKEN'):
        h['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    tree = json.loads(get(f'https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1', h))
    paths = {t['path'] for t in tree.get('tree', []) if t['type'] == 'blob' and t['path'].startswith('assets/')}
except Exception as e:
    print('فهرست فایل‌ها خوانده نشد:', e)

try:
    d = json.load(open('www/data.json', encoding='utf-8'))
    paths |= {v for v in d.get('images', {}).values() if v and not v.startswith(('http', 'data:'))}
    paths |= {f['file'] for f in d.get('fonts', {}).get('custom', []) if f.get('file')}
except Exception as e:
    print('data.json خوانده نشد:', e)

paths |= {'assets/logo.png', 'assets/title.png', 'assets/frame.jpg', 'assets/divider.jpg', 'assets/orn.png'}
for p in sorted(paths):
    save(p)
