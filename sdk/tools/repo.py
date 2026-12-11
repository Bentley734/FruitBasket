#!/usr/bin/env python3
"""repo.py <repo dir> [--mirrors mirrors.json] <app dir>...: add the apps' builds (build/app.json + build/<APP>.elf)
to a FruitBasket repo, and each mirror's latest GitHub release (a payload: an ELF without a phone app).

A repo is a folder served over HTTPS (e.g. a public GitHub repo: its source URL is the repo's page, github.com/<user>/<repo>):
  Release                          Label: the source's name (Origin, Description)
  Packages                         one stanza per app, a blank line between: Package (slug), Name, Version, Date,
                                   Description, Changes, Filename, Size, SHA256, Icon + IconSHA256 (if the app has one),
                                   Depends (packages installed first), Kind (payload: no phone app; else an app),
                                   Start (payload: now = at install, boot = loaded before the game: from the next
                                   boot / phoned run on, game = with each game session), Stop (payload: clean = it stops
                                   when uninstalled, its <dir>/stop; kill = ended by its Running name; else it runs until a restart),
                                   Restart (an update: required = the user is told to close the game, recommended = the
                                   page says so), Running (payload: how to tell it already runs, so it isn't sent twice -
                                   "name <process>", "udp <port>" / "tcp <port>" (its single-instance port), "lock <pid file>",
                                   ";" between), Update (payload: when a new build replaces a running copy - default: once the
                                   game is closed, phoned ends the old one per Stop, then sends it; takeover = the same wait,
                                   but the new build replaces the old one itself; live = at once, even mid-game). Kind host: phoned itself (repo/phoned.json), installed to apps/phoned
  apps/<slug>/<slug>_<version>_<sha8>.elf
  apps/<slug>/icon_<sha12>.bc7     the app's icon for FruitBasket's lists: 128 x 128 BC7 in the game's texture layout (16384 bytes);
                                   named by its hash, so FruitBasket keeps it (cache/icons/<sha256>.bc7) until IconSHA256 changes
Date is set when a version first enters the repo. Older builds' files are removed, but for the one before (lists
fetched before a push still name it).
mirrors.json: [{"slug", "name", "github": "owner/repo", "asset": "file.elf", "description", "start": "now" | "boot" | "game", "stop"?: "clean" | "kill", "running"?, "update"?: "takeover" | "live"}]:
  a payload from the repo's latest GitHub release; {"slug", "github", "app": "x.elf"}: a phone app from it (the release
  also carries its app.json and, if it has one, icon.bc7; name, version, description, changes and depends come from app.json).
local.json (same list, git-ignored): {"slug", "name", "file": "~/path/x.elf", ...} - a payload built on this machine (version: its date).
the release's tag (its last "-" part, a leading v dropped) is the version, its title the changes. GITHUB_TOKEN, if set, is
sent to the GitHub API (its limit without one is 60 requests an hour per address).
make repo runs this with every app; FruitBasket-repo's own workflow runs it with mirrors.json alone, on a schedule."""
import datetime, glob, hashlib, json, os, re, shutil, sys, time, urllib.request

def stanzas(text):
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        d = {}
        for line in block.splitlines():
            if ':' in line: k, v = line.split(':', 1); d[k.strip()] = v.strip()
        if d.get('Package'): out.append(d)
    return out

def fetch(url, accept=None):
    h = {'User-Agent': 'FruitBasket-repo', **({'Accept': accept} if accept else {})}
    if url.startswith('https://api.github.com/') and os.environ.get('GITHUB_TOKEN'): h['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    rq = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(rq, timeout=60) as r: return r.read()

def put(repo, pk, slug, ver, b, fields):
    """b (an ELF) into the repo as <slug>_<ver>.elf; the package's stanza from fields."""
    # the name carries part of its hash: a rebuild of the same version gets a new URL (raw.githubusercontent.com's cache
    # served the old file under the old name for minutes: its SHA256 didn't match the new Packages)
    rel = 'apps/%s/%s_%s_%s.elf' % (slug, slug, ver, hashlib.sha256(b).hexdigest()[:8])
    dst = os.path.join(repo, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
    keep = os.path.join(repo, pk.get(slug, {}).get('Filename', '-'))   # the build before: lists fetched before this push still name it
    for old in glob.glob(os.path.join(repo, 'apps', slug, '*.elf')):
        if old not in (dst, keep): os.remove(old)
    open(dst, 'wb').write(b)
    prev = pk.get(slug, {})
    date = prev['Date'] if prev.get('Version') == ver and prev.get('Date') else datetime.date.today().isoformat()
    pk[slug] = dict({'Package': slug, 'Version': ver, 'Date': date}, **fields, Filename=rel, Size=str(len(b)), SHA256=hashlib.sha256(b).hexdigest())
    print('%-12s %-8s %s %7d bytes' % (slug, ver, date, len(b)))

def local(repo, pk, m):   # {"slug", "name", "file": "~/path/x.elf", "description", "start", "version"?}: a payload built here
    f = os.path.expanduser(m['file']); b = open(f, 'rb').read(); assert b[:4] == b'\x7fELF', (f, 'not an ELF')
    ver = m.get('version') or (open(m['version_file']).read().strip() if m.get('version_file') else time.strftime('%Y%m%d.%H%M', time.localtime(os.path.getmtime(f))))
    prev = pk.get(m['slug'], {})
    fields = {'Name': m['name'], 'Description': m.get('description', ''), 'Changes': m.get('changes', ''),
              'Kind': m.get('kind', 'payload'), 'Start': m.get('start', '' if m.get('kind') == 'host' else 'now'), 'Stop': m.get('stop', ''),
              'Restart': m.get('restart', ''), 'Running': m.get('running', ''), 'Update': m.get('update', ''), 'Homepage': m.get('homepage', '')}
    if prev.get('SHA256') == hashlib.sha256(b).hexdigest() and prev.get('Version') == ver:   # (its stanza still follows the json)
        prev.update(fields); print('%-12s %-8s (unchanged)' % (m['slug'], prev['Version'])); return
    put(repo, pk, m['slug'], ver, b, fields)

def app(repo, pk, j, elf, ic):
    """A phone app (app.json j, its ELF bytes, its icon bytes or None) into the repo."""
    slug, ver = j['slug'], j['version']; icon = ih = ''
    os.makedirs(os.path.join(repo, 'apps', slug), exist_ok=True)
    if ic is not None:   # named by its hash: a file name never changes content, so clients (and caches) keep it until IconSHA256 changes
        ih = hashlib.sha256(ic).hexdigest(); icon = 'apps/%s/icon_%s.bc7' % (slug, ih[:12])
        keep = os.path.join(repo, pk.get(slug, {}).get('Icon') or '-')   # the one before: lists fetched before this push still name it
        for old in glob.glob(os.path.join(repo, 'apps', slug, 'icon*.bc7')):
            if old not in (os.path.join(repo, icon), keep): os.remove(old)
        open(os.path.join(repo, icon), 'wb').write(ic)
    fields = {'Name': j['name'], 'Description': j.get('description', ''), 'Changes': j.get('changes', ''),
              'Icon': icon, 'IconSHA256': ih, 'Depends': ', '.join(j.get('depends', []))}
    prev = pk.get(slug, {})
    if elf is None: prev.update(fields); print('%-12s %-8s (latest release, already here)' % (slug, ver)); return
    put(repo, pk, slug, ver, elf, fields)

def mirror(repo, pk, m):
    if 'file' in m: return local(repo, pk, m)
    r = json.loads(fetch('https://api.github.com/repos/%s/releases/latest' % m['github'], 'application/vnd.github+json'))
    assets = {x['name']: x['browser_download_url'] for x in r['assets']}
    if 'app' in m:   # a phone app: its ELF, app.json and icon.bc7 from the release
        assert m['app'] in assets and 'app.json' in assets, '%s %s: no %s / app.json' % (m['github'], r['tag_name'], m['app'])
        j = json.loads(fetch(assets['app.json'])); assert j['slug'] == m['slug'], (m['slug'], 'app.json says', j['slug'])
        ic = fetch(assets['icon.bc7']) if 'icon.bc7' in assets else None
        prev = pk.get(m['slug'], {})
        here = prev.get('Version') == j['version'] and os.path.exists(os.path.join(repo, prev.get('Filename', '-')))
        elf = None if here else fetch(assets[m['app']])
        assert elf is None or elf[:4] == b'\x7fELF', 'not an ELF'
        return app(repo, pk, j, elf, ic)
    ver = re.sub(r'^v(?=\d)', '', r['tag_name'].rsplit('-', 1)[-1])
    assert m['asset'] in assets, '%s %s: no asset %s' % (m['github'], r['tag_name'], m['asset'])
    if pk.get(m['slug'], {}).get('Version') == ver and os.path.exists(os.path.join(repo, pk[m['slug']].get('Filename', '-'))):
        pk[m['slug']].update({'Name': m['name'], 'Description': m.get('description', ''), 'Start': m.get('start', 'now'), 'Stop': m.get('stop', ''), 'Running': m.get('running', ''), 'Update': m.get('update', '')})
        print('%-12s %-8s (latest release, already here)' % (m['slug'], ver)); return
    b = fetch(assets[m['asset']]); assert b[:4] == b'\x7fELF', 'not an ELF'
    put(repo, pk, m['slug'], ver, b, {'Name': m['name'], 'Description': m.get('description', ''), 'Changes': r.get('name') or r['tag_name'],
                                      'Kind': 'payload', 'Start': m.get('start', 'now'), 'Stop': m.get('stop', ''), 'Running': m.get('running', ''), 'Update': m.get('update', ''), 'Homepage': 'https://github.com/%s' % m['github']})

def main():
    args = sys.argv[2:]; repo = sys.argv[1]; mirrors = []
    while args[:1] == ['--mirrors']: mirrors += json.load(open(args[1])); args = args[2:]
    apps = args
    os.makedirs(repo, exist_ok=True)
    pf = os.path.join(repo, 'Packages')
    pk = {d['Package']: d for d in stanzas(open(pf).read())} if os.path.exists(pf) else {}
    for a in apps:
        j = json.load(open(os.path.join(a, 'build', 'app.json')))
        elf = [e for e in glob.glob(os.path.join(a, 'build', '*.elf')) if not os.path.basename(e).startswith('install-')]
        assert len(elf) == 1, (a, elf)
        ib = os.path.join(a, 'build', 'icon.bc7')
        app(repo, pk, j, open(elf[0], 'rb').read(), open(ib, 'rb').read() if os.path.exists(ib) else None)
    for m in mirrors: mirror(repo, pk, m)
    with open(pf, 'w') as f:
        for d in sorted(pk.values(), key=lambda d: d['Package']):
            f.write(''.join('%s: %s\n' % (k, v.replace('\n', ' ')) for k, v in d.items() if v) + '\n')
    rf = os.path.join(repo, 'Release')
    if not os.path.exists(rf):
        open(rf, 'w').write('Origin: FruitBasket\nLabel: FruitBasket Repo\nDescription: Apps for the GTA VI phone\n')

if __name__ == '__main__':
    main()
