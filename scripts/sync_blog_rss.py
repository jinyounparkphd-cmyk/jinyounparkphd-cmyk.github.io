#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sync the Naver blog RSS feed (rss.blog.naver.com/feelcounseling.xml) into
   data/blog-feed.json for the homepage column room.

Runs in GitHub Actions (daily + manual dispatch) — see .github/workflows/sync-blog.yml.
Only the Naver categories mapped below are kept:
    AI 시대의 상담심리학 -> ai-counseling
    관계와 에니어그램     -> enneagram
    파리 한 달살기        -> paris

Note: the RSS feed gives title, link, category, pubDate and an excerpt only
(description is truncated by Naver, ~600 chars).  Full text of a new column is
not in the RSS; the excerpt card links straight to the Naver blog post.  To copy
a full column onto the homepage, add it to data/columns.json (see docs/HOW_TO_POST.md).
"""
import json, os, re, html, sys, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'blog-feed.json')
RSS_URL = 'https://rss.blog.naver.com/feelcounseling.xml'
BLOG_URL = 'https://blog.naver.com/feelcounseling'
CAT_MAP = {
    'AI 시대의 상담심리학': 'ai-counseling',
    '관계와 에니어그램': 'enneagram',
    '파리 한 달살기': 'paris',
}
KST = timezone(timedelta(hours=9))
MAX_ITEMS = 40


def fetch(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (compatible; feelcounseling-column-sync/1.0)',
        'Accept': 'application/rss+xml, application/xml;q=0.9, */*;q=0.5',
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def strip_html(s):
    s = re.sub(r'<br\s*/?>', ' ', s or '')
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = s.replace('\u200b', '').replace('\xa0', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def excerpt(s, limit=150):
    s = strip_html(s)
    if len(s) <= limit:
        return s
    cut = s[:limit]
    cut = cut.rsplit(' ', 1)[0] if ' ' in cut else cut
    return cut + '…'


def clean_link(link):
    return (link or '').split('?')[0]


def post_id(link):
    m = re.search(r'/(\d+)/?$', clean_link(link))
    return m.group(1) if m else clean_link(link)


def main():
    raw = fetch(RSS_URL)
    root = ET.fromstring(raw)
    ch = root.find('channel')
    items = []
    seen = set()
    for it in ch.findall('item'):
        g = lambda k: (it.findtext(k) or '').strip()
        cat = g('category')
        key = CAT_MAP.get(cat)
        if not key:
            continue
        link = clean_link(g('link'))
        pid = post_id(link)
        if pid in seen:
            continue
        seen.add(pid)
        try:
            dt = parsedate_to_datetime(g('pubDate')).astimezone(KST)
        except Exception:
            dt = datetime.now(KST)
        items.append({
            'id': pid,
            'title': g('title').replace(' : 네이버 블로그', '').strip(),
            'link': link,
            'naverCategory': cat,
            'category': key,
            'date': dt.strftime('%Y-%m-%d'),
            'pubDate': dt.isoformat(timespec='seconds'),
            'excerpt': excerpt(g('description')),
        })
    items.sort(key=lambda x: x['pubDate'], reverse=True)
    items = items[:MAX_ITEMS]

    prev = None
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding='utf-8')).get('items')
        except Exception:
            prev = None

    data = {
        'source': RSS_URL,
        'blogUrl': BLOG_URL,
        'syncedAt': datetime.now(KST).isoformat(timespec='seconds'),
        'categories': CAT_MAP,
        'note': 'RSS gives title, link, category, pubDate and excerpt only. Full text of new posts links to Naver Blog; migrated full texts live in data/columns.json.',
        'items': items,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')
    changed = (prev != items)
    print('synced %d items from %s (changed=%s)' % (len(items), RSS_URL, changed))
    for x in items[:8]:
        print(' -', x['date'], x['category'], '|', x['title'][:60])


if __name__ == '__main__':
    main()
