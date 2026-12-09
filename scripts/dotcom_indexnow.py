#!/usr/bin/env python3
"""Notify IndexNow only after the exact deployed release is reachable."""
import argparse, json, subprocess, time, urllib.request, urllib.error, xml.etree.ElementTree as ET
from pathlib import Path
HOST='bydotcom.com'
BASE='https://'+HOST
KEY='43d5f1a09e764829a70a94116ef282b3'
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'website-v5'

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'DOTCOM-SearchDiscovery/5.2','Cache-Control':'no-cache'})
    with urllib.request.urlopen(req,timeout=15) as res:
        if not res.geturl().startswith(BASE+'/'): raise RuntimeError('Unexpected canonical host: '+res.geturl())
        return res.read()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dry-run',action='store_true');ap.add_argument('--all',action='store_true');args=ap.parse_args()
    sitemap=(SITE/'sitemap.xml').read_bytes();release=json.loads((SITE/'release.json').read_text());key=(SITE/(KEY+'.txt')).read_text().strip();assert key==KEY
    urls=sorted({e.text for e in ET.fromstring(sitemap).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')})
    assert urls and all(u.startswith(BASE+'/') for u in urls)
    if not args.all:
        changed=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD^','HEAD','--','website-v5'],cwd=ROOT,text=True).splitlines()
        candidates={BASE+'/'+f.removeprefix('website-v5/').removesuffix('index.html') for f in changed if f.endswith('/index.html')}
        urls=[u for u in urls if u in candidates]
    if not urls:print('INDEXNOW=SKIPPED_NO_CHANGED_URLS');return
    print('INDEXNOW_URLS='+str(len(urls)),flush=True)
    if args.dry_run:print('INDEXNOW_DRY_RUN=PASS');return
    for attempt in range(12):
        try:
            if json.loads(fetch(BASE+'/release.json'))!=release:raise RuntimeError('Release not yet live')
            if fetch(BASE+'/sitemap.xml')!=sitemap:raise RuntimeError('Sitemap not yet live')
            if fetch(BASE+'/'+KEY+'.txt').decode().strip()!=KEY:raise RuntimeError('Key not yet live')
            break
        except (OSError,ValueError,RuntimeError) as exc:
            print('LIVE_GATE_RETRY',attempt+1,str(exc),flush=True)
            if attempt==11:raise SystemExit('INDEXNOW=HOLD_LIVE_NOT_VERIFIED')
            time.sleep(15)
    print('INDEXNOW_LIVE_GATE=PASS',flush=True)
    payload={'host':HOST,'key':KEY,'keyLocation':BASE+'/'+KEY+'.txt','urlList':urls}
    req=urllib.request.Request('https://api.indexnow.org/indexnow',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json; charset=utf-8','User-Agent':'DOTCOM-SearchDiscovery/5.2'},method='POST')
    with urllib.request.urlopen(req,timeout=30) as res:
        if res.status not in (200,202):raise RuntimeError('Unexpected IndexNow response '+str(res.status))
        print('INDEXNOW_HTTP='+str(res.status));print('INDEXNOW=SUBMITTED_NOT_INDEXED')
if __name__=='__main__':main()
