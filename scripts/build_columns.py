#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build columns.html (칼럼방) from data/columns.json (+ data/blog-feed.json).

Usage:  python3 scripts/build_columns.py      (run from the repository root)

columns.html is a static page (good for search engines).  To add a column,
append one entry to data/columns.json and push — the GitHub Actions workflow
"Build columns page" regenerates columns.html automatically.
"""
import json, os, re, html, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if os.path.basename(os.path.dirname(os.path.abspath(__file__))) == 'scripts' else os.getcwd()
DATA = os.path.join(ROOT, 'data', 'columns.json')
FEED = os.path.join(ROOT, 'data', 'blog-feed.json')
SHELL = os.path.join(ROOT, 'research.html')
OUT = os.path.join(ROOT, 'columns.html')

SITE = 'https://feelcounseling.kr'
BLOG = 'https://blog.naver.com/feelcounseling'

CAT_LINE = {'ai-counseling': 'AI & Counseling', 'enneagram': 'Relationship & Enneagram', 'paris': 'Paris, One Month'}


def esc(s):
    return html.escape(s or '', quote=True)


def linkify(t):
    t = esc(t)
    t = re.sub(r'(https?://[^\s<]+)', lambda m: '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (m.group(1), m.group(1)), t)
    return t


def render_blocks(blocks):
    out = []
    for b in blocks:
        t = b.get('t')
        if t == 'h':
            out.append('<h3 class="col-h">%s</h3>' % esc(b['text']))
        elif t == 'p':
            cls = 'col-sub col-em' if b.get('em') else 'col-sub'
            out.append('<p class="%s">%s</p>' % (cls, linkify(b['text'])))
        elif t == 'quote':
            out.append('<blockquote>%s</blockquote>' % linkify(b['text']))
        elif t == 'ul':
            items = ''.join('<li>%s</li>' % linkify(x) for x in b.get('items', []))
            out.append('<ul class="article-list">%s</ul>' % items)
        elif t == 'img':
            cap = '<figcaption>%s</figcaption>' % esc(b['caption']) if b.get('caption') else ''
            out.append('<figure class="article-fig"><img src="%s" alt="%s" loading="lazy">%s</figure>' % (esc(b['src']), esc(b.get('alt', '')), cap))
        elif t == 'info':
            items = ''.join('<li>%s</li>' % linkify(x) for x in b.get('items', []))
            out.append('<div class="article-info"><b>%s</b><ul>%s</ul></div>' % (esc(b.get('title', '')), items))
        elif t == 'note':
            out.append('<p class="article-note">%s</p>' % linkify(b['text']))
        elif t == 'sign':
            out.append('<p class="article-sign">%s</p>' % esc(b['text']))
        elif t == 'next':
            out.append('<p class="article-next">%s</p>' % esc(b['text']))
        elif t == 'tags':
            out.append('<div class="article-tags">%s</div>' % ''.join('<span>%s</span>' % esc(x) for x in b.get('items', [])))
        elif t == 'refs':
            out.append('<ul class="article-refs">%s</ul>' % ''.join('<li>%s</li>' % linkify(x) for x in b.get('items', [])))
        elif t == 'url':
            out.append('<p class="article-url"><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></p>' % (esc(b['href']), esc(b.get('text') or b['href'])))
        elif t == 'book':
            link = ''
            if b.get('link'):
                link = '<p><a class="article-url-a" href="%s" target="_blank" rel="noopener noreferrer">%s →</a></p>' % (esc(b['link']), esc(b.get('linkLabel', '자세히 보기')))
            out.append('<div class="article-book"><p class="ab-t">%s</p>%s<p>%s</p>%s</div>' % (
                esc(b.get('title', '')),
                '<p class="ab-m">%s</p>' % esc(b['meta']) if b.get('meta') else '',
                linkify(b.get('desc', '')),
                link))
        elif t == 'html':
            out.append(b['html'])
    return '\n'.join(out)


def display_title(col, catname):
    t = col.get('title', '')
    if col.get('series') and catname and col['category'] == 'ai-counseling':
        return '[%s] %s' % (col['series'], t)
    return t


def render_column(col, catname):
    body = render_blocks(col.get('content', []))
    src = ('<div class="col-src"><span>원문</span><a href="%s" target="_blank" rel="noopener noreferrer">네이버 블로그에서 원문 보기 →</a>'
           '<span>네이버 블로그에 연재한 글을 그대로 옮겨 실었습니다.</span></div>') % esc(col.get('naverUrl', ''))
    return ('<details class="col-card" id="%s" data-cat="%s">\n'
            '  <summary>\n'
            '    <span class="col-tag">%s</span>\n'
            '    <span class="col-title">%s</span>\n'
            '    <span class="col-sum">%s</span>\n'
            '    <span class="col-meta"><span>%s</span><span class="dot">·</span><span>%s</span><span class="dot">·</span><span>네이버 블로그 연재</span></span>\n'
            '    <span class="col-more">전문 읽기</span>\n'
            '    <svg class="chev" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>\n'
            '  </summary>\n'
            '  <div class="col-body">\n%s\n%s\n  </div>\n'
            '</details>') % (esc(col['slug']), esc(col['category']), esc(catname), esc(display_title(col, catname)),
                              esc(col.get('excerpt', '')), esc(col.get('date', '')),
                              esc(col.get('series') or catname), body, src)


def render_feed_item(it, catname):
    return ('<a class="col-feed-card" href="%s" target="_blank" rel="noopener noreferrer">\n'
            '  <span class="col-tag">네이버 블로그 새 글</span>\n'
            '  <span class="col-title">%s</span>\n'
            '  <span class="col-sum">%s</span>\n'
            '  <span class="col-meta"><span>%s</span><span class="dot">·</span><span>%s</span><span class="dot">·</span><span>네이버 블로그에서 전문 보기 →</span></span>\n'
            '</a>') % (esc(it['link']), esc(it['title']), esc(it.get('excerpt', '')), esc(it.get('date', '')), esc(catname))


def blog_id(url):
    m = re.search(r'/(\d+)/?$', url or '')
    return m.group(1) if m else (url or '')


def main():
    data = json.load(open(DATA, encoding='utf-8'))
    feed = {'items': []}
    if os.path.exists(FEED):
        try:
            feed = json.load(open(FEED, encoding='utf-8'))
        except Exception:
            feed = {'items': []}
    cats = data['categories']
    catname = {c['key']: c['name'] for c in cats}
    columns = data.get('columns', [])
    known_ids = set(blog_id(c.get('naverUrl', '')) for c in columns)

    feed_items = [it for it in feed.get('items', []) if it.get('id') not in known_ids and it.get('category') in catname]

    tabs = ['<button type="button" class="crtab is-active" data-filter="all" aria-pressed="true">전체 <span>%d</span></button>' % (len(columns) + len(feed_items))]
    blocks_html = []
    for c in cats:
        key = c['key']
        cols = [x for x in columns if x['category'] == key]
        fts = [x for x in feed_items if x['category'] == key]
        total = len(cols) + len(fts)
        soon = c.get('status') == 'soon'
        badge = '<span class="soon">연재 예정</span>' if (soon and total == 0) else '<span>%d</span>' % total
        tabs.append('<button type="button" class="crtab" data-filter="%s" aria-pressed="false">%s %s</button>' % (esc(key), esc(c['name']), badge))

        parts = []
        parts.append('<div class="crblock-head">\n  <p class="cr-line">%s</p>\n  <h2>%s</h2>\n  <p>%s</p>\n</div>' % (esc(CAT_LINE.get(key, 'Columns')), esc(c['name']), esc(c.get('desc', ''))))
        if soon and total == 0:
            parts.append('<div class="cr-soon">\n  <span class="soon-pill">연재 예정</span>\n  <h2>%s</h2>\n  <p>%s</p>\n</div>' % (esc(c['name']), esc(c.get('desc', ''))))
        else:
            if fts:
                parts.append('<p class="feed-h">네이버 블로그에 새로 올라온 글</p>\n<div class="col-list">\n%s\n</div>' % '\n'.join(render_feed_item(it, c['name']) for it in fts))
            if cols:
                parts.append('<div class="col-list">\n%s\n</div>' % '\n'.join(render_column(x, c['name']) for x in cols))
        blocks_html.append('<section class="crblock" data-crblock="%s" aria-label="%s">\n%s\n</section>' % (esc(key), esc(c['name']), '\n'.join(parts)))

    main_html = '''<main id="main">
  <section class="page-hero" aria-labelledby="pageTitle">
    <div class="wrap">
      <nav class="crumb" aria-label="현재 위치"><a href="index.html">홈</a><span aria-hidden="true">›</span><span aria-current="page">칼럼방</span></nav>
      <p class="eyebrow">Columns</p>
      <h1 id="pageTitle">칼럼방</h1>
      <p class="page-lead">
        <strong>박진윤 소장이 네이버 블로그에 연재하는 칼럼</strong>을 홈페이지에도 같은 카테고리로 그대로 옮겨 실었습니다.
        인공지능 시대의 상담심리학, 관계와 에니어그램, 그리고 곧 시작할 파리 한 달살기 이야기를 이곳에서 읽으실 수 있습니다.
      </p>
      <div class="hero-actions">
        <a class="btn btn-kakao" href="https://blog.naver.com/feelcounseling" target="_blank" rel="noopener noreferrer">
          <span class="kk" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3.2C6.7 3.2 2.4 6.5 2.4 10.6c0 2.6 1.6 4.9 4.1 6.3l-1 3.6c-.1.3.2.5.5.4l4.2-2.8c.6.1 1.2.1 1.8.1 5.3 0 9.6-3.3 9.6-7.6S17.3 3.2 12 3.2Z"/></svg></span>
          네이버 블로그 바로가기
        </a>
        <a class="btn btn-ghost" href="counseling.html#pre-inquiry">가벼운 마음 정리(사전 문의)</a>
      </div>
      <p class="colroom-note">새 글은 네이버 블로그에 먼저 올라가고, 같은 카테고리로 이 칼럼방에도 함께 실립니다. 제목을 누르면 본문이 펼쳐집니다.</p>
    </div>
  </section>

  <section class="sec-tight" id="room" aria-labelledby="roomTitle">
    <div class="wrap">
      <h2 id="roomTitle" class="sr-only">칼럼 카테고리</h2>
      <div class="crtabs" role="group" aria-label="칼럼 카테고리 선택">
        %s
      </div>

      %s
    </div>
  </section>
</main>''' % ('\n        '.join(tabs), '\n\n      '.join(blocks_html))

    shell = open(SHELL, encoding='utf-8').read()
    page = shell

    # ---- head / metadata ---------------------------------------------------
    def sub1(pattern, repl, s, count=1, flags=re.S):
        return re.sub(pattern, repl, s, count=count, flags=flags)

    title = '칼럼방 — AI 시대의 상담심리학 · 관계와 에니어그램 | 박진윤필가족상담연구소'
    desc = ('박진윤필가족상담연구소 칼럼방. AI 시대의 상담심리학, 관계와 에니어그램, 파리 한 달살기(연재 예정) '
            '카테고리로 네이버 블로그(blog.naver.com/feelcounseling)에 연재한 칼럼을 홈페이지에서 그대로 읽을 수 있습니다.')
    page = sub1(r'<title>.*?</title>', '<title>%s</title>' % esc(title), page)
    page = sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), page)
    page = sub1(r'<meta name="keywords" content="[^"]*">',
                '<meta name="keywords" content="%s">' % esc('박진윤 칼럼, AI 시대의 상담심리학, 관계와 에니어그램, 파리 한 달살기, 에니어그램 칼럼, 부부상담 칼럼, 네이버 블로그 칼럼, 박진윤필가족상담연구소'), page)
    page = sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s/columns.html">' % SITE, page)
    page = sub1(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), page)
    page = sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc), page)
    page = sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s/columns.html">' % SITE, page)
    page = sub1(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(title), page)
    page = sub1(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % esc(desc), page)

    # ---- nav aria-current --------------------------------------------------
    page = page.replace('<li><a href="research.html" aria-current="page">연구·저술</a></li>', '<li><a href="research.html">연구·저술</a></li>')
    page = page.replace('<a href="research.html" aria-current="page">연구·저술</a>', '<a href="research.html">연구·저술</a>')
    page = page.replace('<li><a href="columns.html">칼럼방</a></li>', '<li><a href="columns.html" aria-current="page">칼럼방</a></li>')
    page = page.replace('<a href="columns.html">칼럼방</a>', '<a href="columns.html" aria-current="page">칼럼방</a>')

    # ---- main --------------------------------------------------------------
    page, n = re.subn(r'<main id="main">.*?</main>', lambda m: main_html, page, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('main block not found in shell')

    # ---- page script (category tabs / deep links) ---------------------------
    script = '''<script>
(function(){
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.crtab'));
  var blocks = Array.prototype.slice.call(document.querySelectorAll('[data-crblock]'));
  var KEYS = blocks.map(function(b){ return b.getAttribute('data-crblock'); });
  function apply(f){
    tabs.forEach(function(t){
      var on = t.getAttribute('data-filter') === f;
      t.classList.toggle('is-active', on);
      t.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    blocks.forEach(function(b){
      b.hidden = !(f === 'all' || b.getAttribute('data-crblock') === f);
    });
  }
  tabs.forEach(function(t){
    t.addEventListener('click', function(){
      var f = t.getAttribute('data-filter');
      apply(f);
      if (history.replaceState) history.replaceState(null, '', f === 'all' ? '#room' : '#' + f);
    });
  });
  function fromHash(){
    var h = decodeURIComponent(location.hash.replace('#', ''));
    if (KEYS.indexOf(h) >= 0) { apply(h); return; }
    var el = h && document.getElementById(h);
    if (el && el.tagName === 'DETAILS') {
      var block = el.closest('[data-crblock]');
      apply(block ? block.getAttribute('data-crblock') : 'all');
      el.open = true;
      el.scrollIntoView();
    }
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
</script>
</body>'''
    page = page.replace('</body>', script, 1)

    open(OUT, 'w', encoding='utf-8').write(page)
    print('built', OUT, len(page), 'bytes; columns:', len(columns), 'new feed items:', len(feed_items))


if __name__ == '__main__':
    main()
