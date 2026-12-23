# 칼럼방에 글 올리기 — 방법 안내

`feelcounseling.kr`는 GitHub Pages로 운영되는 **정적 사이트**입니다. 방문자가 홈페이지 화면에서 바로 글을 쓰거나 저장하는 기능(로그인·데이터베이스)은 없습니다.
대신 아래 세 가지 방법으로 **칼럼방(`columns.html`)** 에 글이 올라갑니다. 가장 편한 방법은 **1번(네이버 블로그에 쓰면 자동으로 올라오기)** 입니다.

---

## 방법 1 — 네이버 블로그에 쓰면 칼럼방에 자동으로 올라옵니다 (가장 편함)

1. 네이버 블로그 **https://blog.naver.com/feelcounseling** 에 평소처럼 글을 씁니다.
2. 카테고리를 아래 중 하나로 지정합니다. (이름이 정확히 같아야 자동으로 들어옵니다)
   - `AI 시대의 상담심리학` → 칼럼방 **AI 시대의 상담심리학**
   - `관계와 에니어그램` → 칼럼방 **관계와 에니어그램**
   - `파리 한 달살기` → 칼럼방 **파리 한 달살기**
3. 매일 **밤 10시(한국 시간)** GitHub Actions(`Sync Naver blog columns`)가
   네이버 블로그 RSS(`https://rss.blog.naver.com/feelcounseling.xml`)를 읽어
   `data/blog-feed.json`을 갱신하고 `columns.html`을 다시 만듭니다.
   - 바로 보고 싶으면 GitHub 저장소 → **Actions** 탭 → `Sync Naver blog columns` → **Run workflow**
4. 칼럼방의 해당 카테고리 맨 위에 **「네이버 블로그에 새로 올라온 글」** 카드(제목·날짜·요약·원문 링크)가 나타납니다.

> **RSS가 주는 것 / 주지 않는 것**
> 네이버 RSS에는 **제목, 링크, 카테고리, 발행일, 요약(약 600자, 잘림)** 이 들어 있습니다.
> **본문 전체와 사진은 RSS에 없습니다.** 그래서 자동 동기화로는 요약 카드만 붙고, 카드를 누르면 네이버 블로그 원문으로 갑니다.
> 새 글의 **본문 전체를 홈페이지에도 그대로 싣고 싶으면** 방법 2나 방법 3으로 `data/columns.json`에 추가하세요.

---

## 방법 2 — 김다인 실장님에게 보내기 (본문 전체를 그대로 옮길 때)

- 글 본문(텍스트)과 사진을 채팅으로 보내 주면 됩니다.
- `data/columns.json`에 칼럼을 옮겨 싣고, `columns.html`을 다시 만들어 배포합니다.

---

## 방법 3 — `data/columns.json`에 직접 추가하기 (개발자용)

`data/columns.json`의 `columns` 배열에 항목 하나를 더하면 됩니다. 저장소에 push하면 GitHub Actions(`Build columns page`)가 `columns.html`을 자동으로 다시 만듭니다.
로컬에서 미리 보려면 저장소 폴더에서 `python3 scripts/build_columns.py`를 실행한 뒤 `columns.html`을 엽니다.

```json
{
  "slug": "ai-03",
  "category": "ai-counseling",
  "series": "AI 시대의 상담심리학 03",
  "title": "인공지능에게 위로받는 인간",
  "date": "2026-12-26",
  "excerpt": "첫 화면에 보일 한두 문장 요약.",
  "naverUrl": "https://blog.naver.com/feelcounseling/224500000000",
  "content": [
    { "t": "h", "text": "소제목" },
    { "t": "p", "text": "첫 문단." },
    { "t": "img", "src": "assets/columns/ai-03-1.jpg", "alt": "사진 설명" },
    { "t": "quote", "text": "“인용문”" },
    { "t": "ul", "items": ["항목 1", "항목 2"] },
    { "t": "note", "text": "※ 참고 안내" }
  ]
}
```

- `category` 값: `ai-counseling` · `enneagram` · `paris`
- `content` 블록 종류: `p`(문단) `h`(소제목) `quote`(인용) `ul`(목록) `img`(사진) `info`(연구소 안내 상자) `note`(작은 주석) `sign`(날짜·필자) `next`(다음 편 안내) `tags`(해시태그) `refs`(참고문헌) `book`(추천 도서) `url`(링크 한 줄)
- 사진은 `assets/columns/` 폴더에 넣습니다.

### 카테고리 추가·이름 변경

1. `data/columns.json`의 `categories` 배열에 항목 추가 (`key`, `name`, `desc`, 선택 `status: "soon"`).
2. `scripts/sync_blog_rss.py`의 `CAT_MAP`에 네이버 카테고리 이름 → `key`를 추가.

---

## 파일 안내

| 파일 | 역할 |
| --- | --- |
| `data/columns.json` | 칼럼방에 실리는 칼럼 원문 (제목·카테고리·날짜·요약·본문 블록·네이버 원문 링크) |
| `data/blog-feed.json` | 네이버 블로그 RSS 자동 동기화 결과 (매일 22:00 KST) |
| `scripts/sync_blog_rss.py` | RSS → `data/blog-feed.json` |
| `scripts/build_columns.py` | `data/columns.json` + `data/blog-feed.json` → `columns.html` |
| `.github/workflows/sync-blog.yml` | 매일 22:00 KST 자동 동기화 + 수동 실행(`workflow_dispatch`) — 파일은 `docs/github-workflows/sync-blog.yml`에 있음 |
| `.github/workflows/build-columns.yml` | `data/columns.json` · `research.html` 변경 시 `columns.html` 재생성 — 파일은 `docs/github-workflows/build-columns.yml`에 있음 |

> **처음 한 번만 할 일 (관리자)**
> Pickle의 GitHub 연결(GitHub App)에는 워크플로 파일을 올릴 `workflows` 권한이 없어, 이 저장소의 `.github/workflows/` 폴더는 GitHub 웹에서 직접 만들어야 합니다.
> GitHub 저장소(`jinyounparkphd-cmyk/jinyounparkphd-cmyk.github.io`) → **Add file → Create new file** → 파일 이름 `.github/workflows/sync-blog.yml` 로
> `docs/github-workflows/sync-blog.yml` 내용을 붙여넣고 Commit. `build-columns.yml`도 같은 방법으로 한 번만 올리면 그다음부터는 자동으로 돌아갑니다.
| `columns.html` | 칼럼방 페이지 (자동 생성 — 직접 고치지 말고 `data/columns.json`을 고칩니다) |
