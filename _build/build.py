#!/usr/bin/env python3
"""UI/UX 共學講義：把 UIUX共學講義/<章>/ 的講義套上冷色調外殼，產出課程網頁。

講義來源有兩種，以「篇」為單位判斷（同一章可以混用）：
  - .tpl：<章>/_src/<篇>.tpl（第一章全部、第二章開場）
  - 定稿：<章>/定稿/<篇>.v<N>.html（第二章起的新篇；格式見 共學專案/範本/定稿格式.md），取 N 最大的一版
    該章在 chapters.json 有 "pin"（{篇: 版本}）時，定稿只取 pin 列出的篇與版本，其餘不上架。
    選定的版本若有文案修飾稿 <章>/修飾/<篇>.v<N>.m<M>.html（同一個 N），改用 M 最大的修飾稿（格式同定稿）。
    該章只開放一部分時設 "partial": true，最後一份的下一頁按鈕不說「這一章做完了」。
  同一篇兩種都有就失敗。目錄一律是 _src/目錄.tpl（導覽，不在定稿範圍）。
  附錄「附-*」（定稿）：列在目錄，輸出成 CH{n}-appendix.html；不進上一節／下一節的順序，也不列在課程首頁，只有回目錄。
  附加單元（chapters.json 的 "extras"，例如 EX1）：建法同一章，檔名用 "prefix"（EX1-0.html…），頁面標籤用 "label"（附加單元）；
    不算進 16 章、不進課程地圖（course-ux.js 的章節抽屜），首頁列在「附加」區；最後一節的下一頁回課程總目錄。
  下載檔：正文的 href="下載/<檔名>" 指向 <章>/下載/<檔名>，原樣複製到輸出的 <章輸出資料夾>/下載/，連結不改寫、只加 download 屬性；來源缺檔就失敗。

用法（在本倉 course-uiux-designer 根目錄執行）：
  python3 _build/build.py                 # 輸出到本倉根目錄
  python3 _build/build.py --out <資料夾>  # 輸出到別處（預覽用）

做的事：
  1. 依 chapters.json 產生課程首頁 index.html（已開放的章可點，其餘標「即將開放」）。
  2. 每個 status=open 的章：讀 _src/目錄.tpl 決定順序與檔名，R0→CH{n}-0、L{k}→CH{n}-{k}、目錄→index。
  3. 講義 <main> 內容原封不動，只做兩件事：圖片轉出至 <章>/img/*.webp（寬 >1440 縮到 1440、WebP 品質 88，
     加上 width/height/loading/decoding 避免 CLS 與加速開啟），以及站內連結改成新檔名。
  4. 各頁 <style> 裡的示意圖、複製框等專屬規則保留；通用外觀規則改由 theme.css 提供。
  5. 建完自動比對每頁 <main>（去掉圖片資料、還原連結後）和來源完全相同，不同就失敗。
  6. 每頁寫出後，只對這一頁注入密碼關卡（_build/gate.py 的 inject，key 與雜湊取自同一檔），
     並確認每頁剛好一個關卡；不會掃描或改動其他頁面與其他課程。
定稿頁另外：開頭的審核註解拿掉，其餘正文原樣放進 <main id="main" data-正文>；<img src="圖/…"> 換成內嵌 JPEG（路徑相對於章資料夾）；
色票依 data-value 產生樣式；互動元件依名稱附上執行時的 script。正文不加任何字。
不會修改 UIUX共學講義 資料夾內任何檔案。
"""
import argparse, datetime, hashlib, html, json, re, shutil, sys, unicodedata
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
COURSE_DIR = HERE.parent
REPO = COURSE_DIR  # 2026-12-13 拆成獨立倉：課程資料夾就是倉的根目錄，source_root 以這裡為基準
sys.path.insert(0, str(HERE))
from gate import inject as inject_gate, GATE_KEY, GATE_HASH  # noqa: E402
HUB_URL = "https://skypai0326.github.io/courses/index.html"  # 頂部 logo 回課程總覽（本倉 CLAUDE.md 第 3 條）
CN = "零一二三四五六七八九十"

# 講義原始 CSS 中，改由 theme.css 統一提供的規則（選擇器正規化後比對）
BASE_SELECTORS = {
    ":root", "*", "body", "main", "h1", ".lead", "h2", "h2.sub", "h3", "p", ".part", ".box",
    ".box p:last-child, .box ul:last-child, .box ol:last-child", ".eg", "table", "th, td", "th",
    ".step", ".step h3", ".step .num", ".step img", ".see", ".see b", ".cap", "code", "details",
    "summary", ".btn", ".btn:hover", ".btn:active", ".btn::after",
}
CHROME_PREFIXES = (".toc", ".stage", ".checker")  # 整組由 theme.css 重新定義

# 定稿：模板畫得出來的 data-kind（標籤 → 可用的種類）。長條沒有做，用到就擋下。
DRAFT_KINDS = {
    "p": {"位置", "眉標", "註", "導言", "段", "看到", "範例", "圖說"},
    "section": {"讀完之後", "步驟", "重點"},
    "pre": {"複製"}, "code": {"複製"}, "a": {"按鈕"}, "span": {"色票"},
    "figure": {"互動", "示意"},
}
INTERACTIVE = {"對比檢查器": "contrast-checker.js"}  # 互動名稱 → _build 裡的執行時 script
DRAFT_HEADER = re.compile(r"\A\s*<!--\s*(?:定稿|修飾).*?-->[ \t]*\r?\n?", re.S)  # 定稿／修飾檔開頭那一個審核註解
SEG_HEADING_RE = re.compile(r'<p(\b[^>]*\bdata-kind="段"[^>]*)>(.*?)</p>', re.S)
FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="12" fill="#1e736b"/>'
    '<path d="M18 18h10v20c0 5.5 2.5 8 7 8s7-2.5 7-8V18h10v20c0 11-6.5 17-17 17S18 49 18 38V18z" fill="#fcfdfe"/>'
    '</svg>\n'
)


def upgrade_segment_headings(fragment):
    """將定稿頁的 <p data-kind="段"> 升級為語意 <h2 data-kind="段">，修補 h1→h3 標題跳級。"""
    return SEG_HEADING_RE.sub(r"<h2\1>\2</h2>", fragment)


def nfc(s):
    return unicodedata.normalize("NFC", s)


def fail(msg):
    sys.exit(f"[build] 失敗：{msg}")


def cn_num(n):
    if n <= 10:
        return CN[n]
    if n < 20:
        return "十" + (CN[n - 10] if n > 10 else "")
    return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")


# ── CSS ─────────────────────────────────────────────
def split_rules(css):
    """回傳 [(prelude, body)]；@media 的 body 是巢狀字串。"""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, depth, start, prev_end, pre = [], 0, 0, 0, ""
    for i, ch in enumerate(css):
        if ch == "{":
            if depth == 0:
                pre, start = css[prev_end:i].strip(), i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                out.append((pre, css[start + 1:i]))
                prev_end = i + 1
    if depth != 0 or css[prev_end:].strip():
        fail("CSS 大括號不成對或有殘留內容")
    return out


def norm_sel(s):
    return re.sub(r"\s+", " ", s.strip())


def sanitize_decls(body, where):
    def radius(m):
        val = m.group(1)
        new = re.sub(r"(\d+(?:\.\d+)?)px", lambda n: "8px" if 8 < float(n.group(1)) < 50 else n.group(0), val)
        return f"border-radius:{new}"
    body = re.sub(r"border-radius\s*:\s*([^;}]+)", radius, body)
    body = re.sub(r"box-shadow\s*:\s*0 0 0 (\d+px) (#[0-9A-Fa-f]{3,6})", r"outline:\1 solid \2", body)
    if "box-shadow" in body or "gradient" in body:
        fail(f"{where} 有無法自動轉換的 box-shadow／gradient：{body.strip()[:80]}")
    return body


def page_css(css, where):
    kept = []
    for pre, body in split_rules(css):
        if pre.startswith("@media"):
            inner = [f"{p}{{{sanitize_decls(b, where).strip()}}}" for p, b in split_rules(body)
                     if keep_rule(p)]
            if inner:
                kept.append(f"{norm_sel(pre)}{{{''.join(inner)}}}")
        elif pre.startswith("@"):
            fail(f"{where} 有不認得的 CSS 區塊：{pre}")
        elif keep_rule(pre):
            kept.append(f"{norm_sel(pre)}{{{sanitize_decls(body, where).strip()}}}")
    return "\n".join(kept)


def keep_rule(sel):
    s = norm_sel(sel)
    if s in BASE_SELECTORS:
        return False
    parts = [p.strip() for p in s.split(",")]
    if all(p.startswith(CHROME_PREFIXES) for p in parts):
        return False
    return True


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    css = re.sub(r";}", "}", css)
    return css.strip()


# ── 圖片（外部 WebP，保留清晰解析度最高 1440px，避免 Base64 拖慢開啟） ──
IMG_MAX_WIDTH = 1440
IMG_WEBP_QUALITY = 88


def export_webp(src_path, rel_key, img_dir, cache):
    """將來源圖轉為 WebP 輸出到 <章>/img/，回傳 (相對路徑, width, height)。同章重複引圖自動共用。"""
    if rel_key in cache:
        return cache[rel_key]
    if not src_path.is_file():
        fail(f"找不到圖片：{src_path}")
    h = hashlib.sha1(nfc(rel_key).encode("utf-8")).hexdigest()[:8]
    stem_ascii = re.sub(r"[^A-Za-z0-9_-]+", "", Path(rel_key).stem)[:24].strip("_-")
    fname = f"{stem_ascii}-{h}.webp" if stem_ascii else f"img-{h}.webp"
    img_dir.mkdir(parents=True, exist_ok=True)
    out_path = img_dir / fname
    if out_path.is_file() and out_path.stat().st_mtime >= src_path.stat().st_mtime:
        with Image.open(out_path) as im:
            w, ht = im.size
    else:
        with Image.open(src_path) as im:
            if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                im = im.convert("RGBA")
            else:
                im = im.convert("RGB")
            if im.width > IMG_MAX_WIDTH:
                im = im.resize((IMG_MAX_WIDTH, round(im.height * IMG_MAX_WIDTH / im.width)), Image.LANCZOS)
            w, ht = im.size
            im.save(out_path, "WEBP", quality=IMG_WEBP_QUALITY, method=4)
    res = (f"img/{fname}", w, ht)
    cache[rel_key] = res
    return res


def rewrite_images(main_html, chap_dir, img_dir, cache, is_tpl):
    """替換 <img ...> 裡的圖片為外部 WebP，補上 width/height/loading/decoding，回傳 (新 HTML, 圖片數)。"""
    count = [0]
    if is_tpl:
        def sub_tpl(m):
            tag_open, rel, tag_close = m.group(1), m.group(2), m.group(3)
            src, w, h = export_webp(chap_dir / rel, rel, img_dir, cache)
            idx = count[0]
            count[0] += 1
            loading = "" if idx == 0 else ' loading="lazy"'
            return f'{tag_open}src="{src}" width="{w}" height="{h}"{loading} decoding="async"{tag_close}'
        out = re.sub(r'(<img\b[^>]*?\s)src="\{\{IMG:([^}]+)\}\}"([^>]*>)', sub_tpl, main_html)
        left = re.findall(r"\{\{[^}]+\}\}", out)
        if left:
            fail(f"有沒替換的佔位符：{left}")
        return out, count[0]
    else:
        def sub_draft(m):
            tag_open, rel, tag_close = m.group(1), m.group(2), m.group(3)
            if re.match(r"^(https?:|data:)", rel):
                fail(f"圖片要用相對路徑（圖/…）：{rel[:60]}")
            src, w, h = export_webp(chap_dir / rel, rel, img_dir, cache)
            idx = count[0]
            count[0] += 1
            loading = "" if idx == 0 else ' loading="lazy"'
            return f'{tag_open}src="{src}" width="{w}" height="{h}"{loading} decoding="async"{tag_close}'
        out = re.sub(r'(<img\b[^>]*?\s)src="([^"]+)"([^>]*>)', sub_draft, main_html)
        return out, count[0]


# ── 解析 .tpl ─────────────────────────────────────────
def parse_tpl(path):
    t = nfc(path.read_text(encoding="utf-8"))
    def one(pat, what):
        m = re.search(pat, t, re.S)
        if not m:
            fail(f"{path.name} 缺 {what}")
        return m
    title = one(r"<title>(.*?)</title>", "<title>").group(1).strip()
    style = one(r"<style>(.*?)</style>", "<style>").group(1)
    body = one(r"<body>(.*)</body>", "<body>").group(1)
    m = one(r"^(.*?)<main>(.*)</main>(.*)$", "<main>")
    before, main, after = m.group(1), m.group(2), m.group(3)
    m2 = re.match(r"^(.*?)<main>(.*)</main>(.*)$", body, re.S)
    if m2.group(1).strip():
        fail(f"{path.name} 的 <main> 前面還有內容，模板不認得")
    rest = re.sub(r"<script>.*?</script>", "", m2.group(3), flags=re.S)
    if rest.strip():
        fail(f"{path.name} 的 </main> 後面有 <script> 以外的內容")
    scripts = re.findall(r"<script>.*?</script>", m2.group(3), re.S)
    return {"title": title, "style": style, "main": m2.group(2), "scripts": scripts}


def parse_draft(path, theme):
    """讀定稿片段。回傳和 parse_tpl 相同的欄位，另加 css（色票）與 desc。"""
    where = f"{path.parent.name}/{path.name}"
    # 開頭的審核註解（<!-- 定稿｜…｜通過:… -->）是共學紀錄，不上架；比照 共學專案/工具/建置.py 拿掉
    t = DRAFT_HEADER.sub("", nfc(path.read_text(encoding="utf-8")), count=1)
    if re.search(r"<(html|head|body|main|style)\b", t, re.I):
        fail(f"{where} 應該是正文片段，不能有 html/head/body/main/style")
    h1 = re.findall(r"<h1>(.*?)</h1>", t, re.S)
    if len(h1) != 1:
        fail(f"{where} 要剛好一個 <h1>，找到 {len(h1)} 個")
    # 示意以外不能有 script／事件屬性（示意也不行）
    if re.search(r"<script\b", t, re.I) or re.search(r"\son[a-z]+\s*=", t, re.I):
        fail(f"{where} 有 script 或事件屬性")
    for tag, kind in re.findall(r"<([a-z0-9]+)\b[^>]*\sdata-kind=\"([^\"]*)\"", t):
        if kind not in DRAFT_KINDS.get(tag, set()):
            fail(f"{where} 用了模板還沒畫的區塊：<{tag} data-kind=\"{kind}\">（先在 theme.css 補樣式並登記到 DRAFT_KINDS）")
    # 示意裡的 class 都要在 theme.css 的 figure[data-kind="示意"] 規則裡定義過
    known = set()
    for pre, body in split_rules(theme):
        for p in ([pre] if not pre.startswith("@") else [p for p, _ in split_rules(body)]):
            if '[data-kind="示意"]' in p:
                known.update(re.findall(r"\.([A-Za-z_][\w-]*)", p))
    for fig in re.findall(r'<figure data-kind="示意">(.*?)</figure>', t, re.S):
        for cls in re.findall(r'class="([^"]*)"', fig):
            for c in cls.split():
                if c not in known:
                    fail(f"{where} 的示意用了 theme.css 沒定義的 class「{c}」（寫成 figure[data-kind=\"示意\"] .{c}）")
    # 色票：data-value 必須是色碼，產生上色規則（不往正文加字）
    css = []
    for v in sorted(set(re.findall(r'<span data-kind="色票" data-value="([^"]*)"', t))):
        if not re.fullmatch(r"[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3}", v):
            fail(f"{where} 的色票 data-value 不是色碼：{v}")
        css.append(f'main[data-正文] span[data-kind="色票"][data-value="{v}"]{{background:#{v}}}')
    if t.count('data-kind="色票"') != len(re.findall(r'<span data-kind="色票" data-value="[^"]*"', t)):
        fail(f"{where} 的色票要寫成 <span data-kind=\"色票\" data-value=\"色碼\">")
    scripts = []
    for name in sorted(set(re.findall(r'<figure data-kind="互動" data-value="([^"]*)"', t))):
        if name not in INTERACTIVE:
            fail(f"{where} 的互動元件「{name}」還沒有對應的 script（可用：{sorted(INTERACTIVE)}）")
        scripts.append("<script>\n" + (HERE / INTERACTIVE[name]).read_text(encoding="utf-8") + "</script>")
    if t.count('data-kind="互動"') != len(re.findall(r'<figure data-kind="互動" data-value="[^"]*"', t)):
        fail(f"{where} 的互動要寫成 <figure data-kind=\"互動\" data-value=\"元件名\">")
    lead = re.search(r'<p data-kind="導言">(.*?)</p>', t, re.S) or re.search(r"<p>(.*?)</p>", t, re.S)
    title = text_of(h1[0])
    return {"title": title, "style": "", "main": t, "scripts": scripts, "css": "\n".join(css),
            "desc": text_of(lead.group(1))[:150] if lead else title}


def find_sources(chap_dir, pin=None):
    """每一篇的來源：{stem: ("tpl"|"定稿", path)}。同一篇兩種都有、或定稿檔名不合規則，就失敗。
    pin（chapters.json 的 "pin"，{篇: 版本}）：有設定時，定稿只取 pin 列出的篇、且只取那一版，
    其餘定稿（審核中的新篇或新版）不上架；pin 列的版本不存在就失敗。沒設定時取 N 最大的一版。"""
    src = {nfc(p.stem): ("tpl", p) for p in (chap_dir / "_src").glob("*.tpl")}
    drafts, found = {}, set()
    d = chap_dir / "定稿"
    if d.is_dir():
        for p in d.glob("*.html"):
            m = re.fullmatch(r"(.+)\.v(\d+)\.html", nfc(p.name))
            if not m:
                fail(f"定稿檔名要是 <篇>.v<版本>.html：{p.name}")
            stem, ver = m.group(1), int(m.group(2))
            found.add((stem, ver))
            if pin is not None and pin.get(stem) != ver:
                continue
            if stem not in drafts or ver > drafts[stem][0]:
                drafts[stem] = (ver, p, 0)
    if pin is not None:
        lost = [f"{k}.v{v}" for k, v in pin.items() if (nfc(k), v) not in found]
        if lost:
            fail(f"chapters.json 的 pin 指定的定稿不存在：{lost}")
    # 選定的版本若有文案修飾稿（<章>/修飾/<篇>.v<N>.m<M>.html，同一個 N），改用 M 最大的修飾稿
    m_dir = chap_dir / "修飾"
    if m_dir.is_dir():
        for p in m_dir.glob("*.html"):
            m = re.fullmatch(r"(.+)\.v(\d+)\.m(\d+)\.html", nfc(p.name))
            if not m:
                fail(f"修飾稿檔名要是 <篇>.v<版本>.m<修飾版>.html：{p.name}")
            stem, ver, mv = m.group(1), int(m.group(2)), int(m.group(3))
            if stem in drafts and drafts[stem][0] == ver and mv > drafts[stem][2]:
                drafts[stem] = (ver, p, mv)
    for stem, (_, p, _) in drafts.items():
        if stem == "目錄":
            fail("目錄是導覽，不寫成定稿；請用 _src/目錄.tpl")
        if stem in src:
            fail(f"「{stem}」同時有 _src/{stem}.tpl 和 定稿/{p.name}，只能留一種")
        src[stem] = ("定稿", p)
    return src


def parse_toc(main):
    items, stage = [], None
    for m in re.finditer(r'<p class="stage">(.*?)</p>|<li><a href="([^"]+)"><span class="no">(.*?)</span><span><span class="t">(.*?)</span>', main):
        if m.group(1) is not None:
            stage = m.group(1)
        else:
            items.append({"href": nfc(m.group(2)), "no": m.group(3), "t": m.group(4), "stage": stage})
    if not items:
        fail("目錄.tpl 找不到任何 .toc 連結")
    return items


def out_name(stem, prefix):
    """prefix：一般章是 CH{n}，附加單元是 chapters.json 的 "prefix"（例如 EX1）。"""
    if stem == "目錄":
        return "index.html"
    if stem.startswith("附-"):
        return f"{prefix}-appendix.html"
    m = re.match(r"^R0-", stem)
    if m:
        return f"{prefix}-0.html"
    m = re.match(r"^L(\d+)-", stem)
    if m:
        return f"{prefix}-{int(m.group(1))}.html"
    fail(f"不認得的講義檔名：{stem}（只支援 R0-*、L<數字>-*、附-*、目錄）")


HREF_ATTR = r'(<[A-Za-z][^<>]*?\s)href="([^"]*)"'  # 只認標籤裡的 href；正文 <code>href="styles.css"</code> 這類展示用的字不算連結


def rewrite_links(main, name_map, where):
    def sub(m):
        href = nfc(m.group(2))
        if re.match(r"^(https?:|mailto:|#)", href):
            return m.group(0)
        if href in name_map:
            return f'{m.group(1)}href="{name_map[href]}"'
        fail(f"{where} 有對不上的站內連結：{href}")
    return re.sub(HREF_ATTR, sub, main)


def mark_download(main):
    """下載檔的連結加上 download 屬性（點了直接下載，不開分頁）；只加屬性，正文的字不動。"""
    return re.sub(r'href="(下載/[^"]*)"', r'href="\1" download', main)


def text_of(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def count_steps(main_html):
    """計算本節實作步驟數。"""
    return len(re.findall(r'<section\b[^>]*\bdata-kind="步驟"|<div\b[^>]*\bclass="[^"]*\bstep\b', main_html))


_CONCEPT_MAP = None
_CONCEPT_MAP_USED = set()


def concept_map_for(key, main_html, src_path, where):
    """concept-map.json 裡這一頁的對照；標題、步驟編號、定稿版本對不上就失敗。沒有對照回傳 None。"""
    global _CONCEPT_MAP
    if _CONCEPT_MAP is None:
        p = HERE / "concept-map.json"
        _CONCEPT_MAP = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    entry = _CONCEPT_MAP.get(key)
    if entry is None:
        return None
    _CONCEPT_MAP_USED.add(key)
    ver = re.fullmatch(r"(.+\.v\d+)(?:\.m\d+)?\.html", nfc(src_path.name))
    if not ver or ver.group(1) != nfc(entry["src"]):
        fail(f"concept-map.json 的 {key} 是照 {entry['src']} 對的，現在上架的是 {src_path.name}：請重新確認對照再改 src")
    titles = {text_of(t) for t in re.findall(r'<(?:p|h2) data-kind="段">(.*?)</(?:p|h2)>', main_html, re.S)}
    steps = set(re.findall(r'<section data-kind="步驟" data-label="([^"]+)"', main_html))
    hands = [h["title"] for h in entry.get("handsOn", [])]
    for t in hands + list(entry["concepts"]):
        if t not in titles:
            fail(f"concept-map.json 的 {key} 寫了「{t}」，{where} 沒有這個段標題")
    for t, targets in entry["concepts"].items():
        for x in targets:
            if isinstance(x, int) and str(x) not in steps:
                fail(f"concept-map.json 的 {key}「{t}」指到第 {x} 步，{where} 沒有這一步")
            if isinstance(x, str) and x not in hands:
                fail(f"concept-map.json 的 {key}「{t}」指到「{x}」，它要先列在 handsOn")
    return {k: v for k, v in entry.items() if k != "src"}


def ux_scripts(page_meta, rel_prefix):
    payload = json.dumps(page_meta, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<script>window.__UIUX_PAGE={payload};</script>\n'
            f'<script src="{rel_prefix}assets/shared/course-ux.js" defer></script>\n')


# ── 外殼 ─────────────────────────────────────────────
def head(cfg, title, desc, url, rel_prefix, extra_css=""):
    e = html.escape
    page_style = f'<style id="page-css">{extra_css}</style>\n' if extra_css.strip() else ""
    return f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="弄一下工作室">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(cfg['og_image'])}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<link rel="icon" type="image/svg+xml" href="{rel_prefix}assets/shared/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@400;500;700&amp;family=Noto+Sans+TC:wght@400;500;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel_prefix}assets/shared/theme.css">
{page_style}<script>(function(){{try{{var p=JSON.parse(localStorage.getItem('uiux_prefs_v1')||'{{}}'),r=document.documentElement,th=p.theme||(window.matchMedia&&window.matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');if(th&&th!=='light')r.setAttribute('data-theme',th);if(p.font&&p.font!=='md')r.setAttribute('data-font',p.font);if(p.os&&p.os!=='all')r.setAttribute('data-os',p.os)}}catch(e){{}}}})()</script>
</head>
<body>
<a href="#main" class="skip-link">跳至主要內容</a>
"""


def topbar(root, course_href, cfg, tag):
    """舊版 .topbar：站名｜課程名（連到總目錄）｜目前位置標籤。"""
    sub = (f'<a class="sub" href="{course_href}">{cfg["short"]}</a>' if course_href
           else f'<span class="sub">{cfg["short"]}</span>')
    tag_html = f'<span class="tag">{tag}</span>' if tag else ""
    return f'<header class="topbar"><a class="logo" href="{root}">弄一下工作室</a>{sub}{tag_html}</header>\n'


def foot(cfg, built, note):
    return (f'<footer class="footer"><span>弄一下工作室 · {cfg["short"]}</span>'
            f'<small data-platform-version="{cfg["platform_version"]}" data-built-at="{built}">{note}</small></footer>\n')


def pager(prev, nxt, extra=None):
    """舊版 .nav：左邊外框按鈕回上一份，右邊實心按鈕到下一份（可附次要按鈕）。prev/nxt/extra = (href, 文字)。"""
    if not prev and not nxt and not extra:
        return ""
    out = ['<nav class="nav" aria-label="上一節與下一節">']
    if prev:
        out.append(f'<a href="{prev[0]}">← {prev[1]}</a>')
    if extra and nxt:
        out.append('<span class="nav-right">')
        out.append(f'<a href="{extra[0]}">{extra[1]}</a>')
        out.append(f'<a class="primary" href="{nxt[0]}">{nxt[1]} →</a>')
        out.append('</span>')
    elif nxt:
        out.append(f'<a class="primary" href="{nxt[0]}">{nxt[1]} →</a>')
    elif extra:
        out.append(f'<a href="{extra[0]}">{extra[1]}</a>')
    out.append("</nav>\n")
    return "".join(out)


# ── 建置 ─────────────────────────────────────────────
def build_chapter(cfg, ch, src_root, out_dir, theme, built, report, next_ch=None, extra_unit=False):
    # extra_unit：附加單元（chapters.json 的 "extras"），用 code／prefix／label 取代章號
    n = ch["code"] if extra_unit else ch["no"]
    prefix = ch["prefix"] if extra_unit else f"CH{n}"
    src = src_root / ch["src"] / "_src"
    chap_dir = src_root / ch["src"]
    if not src.is_dir():
        fail(f"找不到章節來源：{src}")
    pin = {nfc(k): v for k, v in ch["pin"].items()} if "pin" in ch else None
    tpls = find_sources(chap_dir, pin)
    if tpls.get("目錄", ("",))[0] != "tpl":
        fail(f"{src} 缺 目錄.tpl")
    toc_tpl = parse_tpl(tpls["目錄"][1])
    toc = parse_toc(toc_tpl["main"])
    name_map = {"目錄.html": "index.html"}
    for stem in tpls:
        name_map[f"{stem}.html"] = out_name(stem, prefix)
    if len([s for s in tpls if s.startswith("附-")]) > 1:
        fail(f"{ch['src']} 只支援一篇附錄（附-*），輸出檔名 {prefix}-appendix.html")
    toc_stems = [it["href"][:-5] for it in toc]
    missing = [s for s in toc_stems if s not in tpls]
    extra = [s for s in tpls if s != "目錄" and s not in toc_stems]
    if missing:
        fail(f"目錄連到不存在的講義：{missing}")
    if extra:
        fail(f"有講義沒列在目錄：{extra}")

    ch_label = ch["label"] if extra_unit else f"第{cn_num(n)}章"
    dest = out_dir / ch["dir"]
    dest.mkdir(parents=True, exist_ok=True)
    img_dir = dest / "img"
    img_cache = {}
    chain = [it for it in toc if not it["href"].startswith("附-")]  # 上一節／下一節的順序，不含附錄
    ch_items = {}
    for idx, stem in enumerate(["目錄"] + toc_stems):
        kind, path = tpls[stem]
        if kind == "tpl":
            tpl = parse_tpl(path)
            where = f"{ch['src']}/{stem}.tpl"
        else:
            tpl = parse_draft(path, theme)
            where = f"{ch['src']}/{path.parent.name}/{path.name}"
        for href in sorted(set(re.findall(r'href="(下載/[^"]*)"', nfc(tpl["main"])))):
            fn = href[len("下載/"):]
            srcf = chap_dir / "下載" / fn
            if not fn or "/" in fn or fn.startswith(".") or not srcf.is_file():
                fail(f"{where} 的下載連結找不到來源檔：{chap_dir.name}/{href}")
            (dest / "下載").mkdir(exist_ok=True)
            shutil.copyfile(srcf, dest / "下載" / fn)
            name_map[href] = href  # 連結不改寫
        main = mark_download(rewrite_links(tpl["main"], name_map, where))
        if kind == "tpl":
            main, nimg = rewrite_images(main, chap_dir, img_dir, img_cache, is_tpl=True)
            extra_css = minify(page_css(tpl["style"], where))
            lead = re.search(r'<p class="lead">(.*?)</p>', tpl["main"], re.S)
            desc = text_of(lead.group(1))[:150] if lead else tpl["title"]
        else:
            main = upgrade_segment_headings(main)
            main, nimg = rewrite_images(main, chap_dir, img_dir, img_cache, is_tpl=False)
            extra_css = minify(tpl["css"])
            desc = tpl["desc"]
        fname = name_map[f"{stem}.html"]
        url = f"{cfg['site_url']}{ch['dir']}/{'' if fname == 'index.html' else fname}"
        title = f"{tpl['title']}｜{cfg['short']}"
        chars = len(re.sub(r"\s+", "", text_of(tpl["main"])))
        nav_extra = None
        if stem == "目錄":
            tag = f"{ch_label}目錄"
            first = chain[0]
            prev = ("../index.html", "課程總目錄")
            nxt = (name_map[first["href"]], f"從{first['no']}開始：{first['t']}")
            if next_ch:
                nav_extra = (f"../{next_ch['dir']}/index.html", f"下一章：第{cn_num(next_ch['no'])}章")
            page_meta = {"type": "toc", "ch": n}
        elif stem.startswith("附-"):
            steps = count_steps(tpl["main"])
            tag = f"{ch_label} · {toc[idx - 1]['no']}"
            prev, nxt = ("index.html", f"{ch_label}目錄"), None
            page_meta = {"type": "appendix", "key": f"{ch['dir']}/{fname}", "ch": n, "les": -1,
                         "steps": steps, "chars": chars, "label": f"{ch_label} {toc[idx - 1]['no']}"}
            ch_items["appendix"] = {"f": fname, "no": toc[idx - 1]["no"], "t": toc[idx - 1]["t"], "s": steps, "c": chars}
        else:
            steps = count_steps(tpl["main"])
            k = chain.index(toc[idx - 1])
            it = chain[k]
            tag = f"{ch_label} · {it['no']}"
            les_no = 0 if stem.startswith("R0-") else int(re.match(r"^L(\d+)-", stem).group(1))
            page_meta = {"type": "lesson", "key": f"{ch['dir']}/{fname}", "ch": n, "les": les_no,
                         "steps": steps, "chars": chars, "label": f"{ch_label} {it['no']}：{it['t']}"}
            cmap = concept_map_for(page_meta["key"], tpl["main"], path, where)
            if cmap:
                page_meta["map"] = cmap
            ch_items[str(les_no)] = {"f": fname, "no": it["no"], "t": it["t"], "s": steps, "c": chars}
            if k == 0:
                prev = ("index.html", f"{ch_label}目錄")
            else:
                p = chain[k - 1]
                prev = (name_map[p["href"]], f"上一節：{p['t']}")
            if k < len(chain) - 1:
                q = chain[k + 1]
                nxt = (name_map[q["href"]], f"下一節：{q['t']}")
            elif not ch.get("partial") and next_ch:
                nav_extra = ("index.html", f"回到{ch_label}目錄")
                nxt = (f"../{next_ch['dir']}/index.html", f"下一章：第{cn_num(next_ch['no'])}章｜{next_ch['title']}")
            elif extra_unit and not ch.get("partial"):
                nav_extra = ("index.html", f"回到{ch_label}目錄")
                nxt = ("../index.html", f"這個{ch_label}做完了，回到課程總目錄")
            else:
                nxt = ("index.html", f"目前開放到這一節，回到{ch_label}目錄" if ch.get("partial")
                       else f"這一章做完了，回到{ch_label}目錄")
        main_open = '<main id="main">' if kind == "tpl" else '<main id="main" data-正文>'
        page = (head(cfg, title, desc, url, "../", extra_css) + topbar(HUB_URL, "../index.html", cfg, tag)
                + f'{main_open}{main}</main>\n' + pager(prev, nxt, nav_extra) + foot(cfg, built, "共學講義")
                + "".join(s + "\n" for s in tpl["scripts"])
                + ux_scripts(page_meta, "../") + "</body>\n</html>\n")
        out = dest / fname
        out.write_text(page, encoding="utf-8")
        add_gate(out)
        verify_main(out, tpl["main"], name_map, where, is_draft=(kind != "tpl"))
        report.append((f"{ch['dir']}/{fname}", f"{stem}（{path.parent.name + ' ' + path.name if kind != 'tpl' else 'tpl'}）",
                       nimg, out.stat().st_size))
    # 清理本章 img/ 裡已不再引用的舊檔
    if img_dir.is_dir():
        used = {v[0].split("/", 1)[1] for v in img_cache.values()}
        for old in img_dir.glob("*.webp"):
            if old.name not in used:
                old.unlink()
    lead = re.search(r'<p class="lead">(.*?)</p>', toc_tpl["main"], re.S)
    return (lead.group(1).strip() if lead else ""), [(name_map[it["href"]], it) for it in chain], ch_items


DRAFT_IMG = r'<img\b[^>]*?\ssrc="([^"]+)"'


def add_gate(out):
    """只對剛寫出的這一頁注入本課的密碼關卡，並確認剛好一個。"""
    inject_gate(out, GATE_KEY, GATE_HASH)
    n = len(re.findall(r'<div id="_gate"[\s>]', out.read_text(encoding="utf-8")))
    if n != 1:
        fail(f"{out.name} 的密碼關卡應該剛好 1 個，現在 {n} 個")


def verify_main(out, tpl_main, name_map, where, is_draft=False):
    got = re.search(r'<main id="main"(?: data-正文)?>(.*)</main>', out.read_text(encoding="utf-8"), re.S).group(1)
    got = re.sub(
        r'src="img/[^"]+\.webp" width="\d+" height="\d+"(?: loading="lazy")? decoding="async"',
        'src="{{IMG}}"',
        got,
    )
    got = re.sub(r"data:image/jpeg;base64,[A-Za-z0-9+/=]+", "{{IMG}}", got)
    exp = re.sub(r"\{\{IMG:[^}]+\}\}", "{{IMG}}", tpl_main)
    exp = re.sub(DRAFT_IMG, lambda m: m.group(0).replace(m.group(1), "{{IMG}}"), exp)
    exp = re.sub(HREF_ATTR, lambda m: f'{m.group(1)}href="{name_map.get(nfc(m.group(2)), m.group(2))}"', exp)
    exp = mark_download(exp)
    if is_draft:
        exp = upgrade_segment_headings(exp)
    if got != exp:
        i = next(k for k in range(min(len(got), len(exp))) if got[k] != exp[k]) if got[:len(exp)] != exp[:len(got)] else min(len(got), len(exp))
        fail(f"{where} 的 <main> 內容和來源不同，位置 {i}：\n來源：{exp[i-40:i+60]!r}\n輸出：{got[i-40:i+60]!r}")


def build_home(cfg, manifest, out_dir, theme, built, opened, extras=()):
    """課程總目錄：舊版首頁的 hero＋從哪裡開始＋總覽表。opened = {章號: (章設定, 目錄lead, [(檔名, 目錄項)])}。"""
    e = html.escape
    chapters, phases = manifest["chapters"], manifest["phases"]
    rows = []
    for ph in phases:
        rows.append(f'<tr><th class="phase-heading" colspan="3" scope="colgroup">{e(ph["name"])}</th></tr>')
        for ch in chapters:
            if not ph["from"] <= ch["no"] <= ph["to"]:
                continue
            label = f"第{cn_num(ch['no'])}章"
            if ch["status"] == "open":
                _, _, toc = opened[ch["no"]]
                parts = "".join(f'<li><a href="{ch["dir"]}/{f}"><span class="pn">{e(it["no"])}</span>{e(it["t"])}</a></li>'
                                for f, it in toc)
                name = (f'<a class="unit-link" href="{ch["dir"]}/index.html">{e(ch["title"])}</a>'
                        f'<ol class="unit-parts">{parts}</ol>')
                rows.append(f'<tr class="is-open"><td class="unit-no">{label}</td><td class="unit-name">{name}</td>'
                            f'<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
            else:
                rows.append(f'<tr class="is-soon"><td class="unit-no">{label}</td><td class="unit-name">{e(ch["title"])}</td>'
                            f'<td class="unit-status"><span class="status-soon">陸續開放中</span></td></tr>')
    # 3 小時收尾包（獨立頁，不由本程式產生）：不用 is-open，才不算進首頁進度與章節篩選
    rows.append('<tr><th class="phase-heading" colspan="3" scope="colgroup">附加</th></tr>')
    # 附加單元（chapters.json 的 extras，本程式產生）：列出各節，同樣用 is-extra，不算進 16 章的進度與篩選
    for ex, _, toc in extras:
        parts = "".join(f'<li><a href="{ex["dir"]}/{f}"><span class="pn">{e(it["no"])}</span>{e(it["t"])}</a></li>'
                        for f, it in toc)
        rows.append(f'<tr class="is-extra"><td class="unit-no">{e(ex["label"])}</td><td class="unit-name">'
                    f'<a class="unit-link" href="{ex["dir"]}/index.html">{e(ex["title"])}</a>'
                    f'<ol class="unit-parts">{parts}</ol></td>'
                    '<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
    rows.append('<tr class="is-extra"><td class="unit-no">收尾包</td><td class="unit-name">'
                '<a class="unit-link" href="portfolio-pack/index.html">3 小時完成一頁作品集</a></td>'
                '<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
    # 連線與動畫對照清單（獨立頁，不由本程式產生）：同收尾包，不用 is-open
    rows.append('<tr class="is-extra"><td class="unit-no">對照清單</td><td class="unit-name">'
                '<a class="unit-link" href="animation-checklist/index.html">到第十四章＋附加單元為止：連線與動畫對照清單</a></td>'
                '<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
    # 完整流程圖展示（獨立頁，不由本程式產生）：同收尾包，不用 is-open
    rows.append('<tr class="is-extra"><td class="unit-no">流程圖</td><td class="unit-name">'
                '<a class="unit-link" href="flow-map/index.html">看一眼就知道每一頁怎麼去哪裡：完整的流程圖</a></td>'
                '<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
    # 帶作品集去面試（收尾包附加頁，獨立頁，不由本程式產生）：同收尾包，不用 is-open
    rows.append('<tr class="is-extra"><td class="unit-no">面試</td><td class="unit-name">'
                '<a class="unit-link" href="portfolio-pack/interview.html">帶作品集去面試：怎麼介紹、印哪些、怎麼講 AI 幫了什麼</a></td>'
                '<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
    # 換一套內容題目包（獨立頁，不由本程式產生）：同收尾包，不用 is-open
    rows.append('<tr class="is-extra"><td class="unit-no">換內容</td><td class="unit-name">'
                '<a class="unit-link" href="content-packs/index.html">換一套內容：8 組題目包，讓你的 App 和同學不一樣</a></td>'
                '<td class="unit-status"><span class="status-open">已開放</span></td></tr>')
    first_no = min(opened)
    ch, lead, toc = opened[first_no]
    ch_label = f"第{cn_num(first_no)}章"
    f0, it0 = toc[0]
    start = (f'<section class="section" aria-labelledby="start-title"><h2 id="start-title">從哪裡開始？</h2>'
             f'<p class="section-lead">{e(cfg["start_lead"])}</p>'
             f'<div class="start-panel"><div class="start-kicker">開始位置｜{ch_label}</div>'
             f'<h3 class="start-title">{e(ch["title"])}</h3><p class="start-copy">{lead}</p>'
             f'<div class="actions"><a class="primary-action" href="{ch["dir"]}/{f0}">從{ch_label}{e(it0["no"])}開始 <span aria-hidden="true">→</span></a>'
             f'<a class="secondary-action" href="{ch["dir"]}/index.html">{ch_label}目錄</a>'
             f'<a class="secondary-action" href="#overview">查看總目錄</a></div></div></section>')
    n_open = sum(1 for c in chapters if c["status"] == "open")
    open_lead = f"全部 {n_open} 章都已開放。" if n_open == len(chapters) else f"目前開放 {n_open} 章，其餘章節陸續開放中。"  # 838A
    overview = (f'<section class="section" id="overview" aria-labelledby="overview-title">'
                f'<h2 id="overview-title">課程總目錄：{len(chapters)} 章</h2>'
                f'<p class="section-lead">{open_lead}從第一章開始，一章做完再進下一章。</p>'
                f'<table class="overview-table"><thead><tr><th scope="col">章</th><th scope="col">名稱</th><th scope="col">狀態</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table></section>')
    main = (f'<section class="hero"><div class="kicker">{e(cfg["kicker"])}</div><h1>{e(cfg["title"])}</h1>'
            f'<p class="hero-lead">{e(cfg["lead"])}</p></section>{start}{overview}')
    page = (head(cfg, cfg["title"], cfg["lead"], cfg["site_url"], "")
            + topbar(HUB_URL, None, cfg, f"{n_open}／{len(chapters)} 章已開放")
            + f'<main id="main" class="home">{main}</main>\n' + foot(cfg, built, "課程總目錄")
            + ux_scripts({"type": "home"}, "") + "</body>\n</html>\n")
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    add_gate(out_dir / "index.html")


def write_shared_assets(out_dir, theme):
    shared = out_dir / "assets" / "shared"
    shared.mkdir(parents=True, exist_ok=True)
    (shared / "theme.css").write_text(minify(theme) + "\n", encoding="utf-8")
    (shared / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")


def write_course_ux(out_dir, course_map, extras_map=()):
    src = (HERE / "course-ux.js").read_text(encoding="utf-8")
    payload = (
        "window.__UIUX_MAP=" + json.dumps(course_map, ensure_ascii=False, separators=(",", ":")) + ";"
        "window.__UIUX_EXTRAS=" + json.dumps(list(extras_map), ensure_ascii=False, separators=(",", ":")) + ";"
    )
    if "/*__UIUX_MAP__*/" not in src:
        fail("_build/course-ux.js 缺 /*__UIUX_MAP__*/ 佔位符")
    dest = out_dir / "assets" / "shared" / "course-ux.js"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(src.replace("/*__UIUX_MAP__*/", payload, 1), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(COURSE_DIR))
    ap.add_argument("--source", default=None, help="講義來源根目錄（預設讀 chapters.json 的 source_root）")
    args = ap.parse_args()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((HERE / "chapters.json").read_text(encoding="utf-8"))
    cfg = manifest["course"]
    src_root = Path(args.source).resolve() if args.source else (REPO / manifest["source_root"]).resolve()
    theme = (HERE / "theme.css").read_text(encoding="utf-8")
    built = datetime.date.today().isoformat()
    report, opened, course_map = [], {}, {}
    open_list = [c for c in manifest["chapters"] if c["status"] == "open"]
    next_by_no = {open_list[i]["no"]: open_list[i + 1] for i in range(len(open_list) - 1)}
    for ch in manifest["chapters"]:
        if ch["status"] == "open":
            lead, toc, ch_items = build_chapter(
                cfg, ch, src_root, out_dir, theme, built, report, next_ch=next_by_no.get(ch["no"])
            )
            opened[ch["no"]] = (ch, lead, toc)
            course_map[str(ch["no"])] = {"dir": ch["dir"], "title": ch["title"], "items": ch_items}
        elif ch["status"] != "soon":
            fail(f"第 {ch['no']} 章 status 只能是 open 或 soon")
    if not opened:
        fail("至少要有一章 status=open")
    # 附加單元：不進 next_by_no（第十六章的導覽不變）、不進 course_map（16 章總進度不變）；另透過 __UIUX_EXTRAS 提供抽屜入口
    extras, extras_map = [], []
    for ex in manifest.get("extras", []):
        if ex["status"] == "open":
            lead, toc, ex_items = build_chapter(cfg, ex, src_root, out_dir, theme, built, report, extra_unit=True)
            extras.append((ex, lead, toc))
            extras_map.append({
                "type": "unit", "code": ex["code"], "label": ex["label"],
                "dir": ex["dir"], "title": ex["title"], "items": ex_items,
            })
        elif ex["status"] != "soon":
            fail(f"附加單元 {ex['code']} status 只能是 open 或 soon")
    extras_map.extend([
        {"type": "link", "label": "收尾包", "href": "portfolio-pack/index.html", "title": "3 小時完成一頁作品集"},
        {"type": "link", "label": "對照清單", "href": "animation-checklist/index.html", "title": "連線與動畫對照清單"},
        {"type": "link", "label": "流程圖", "href": "flow-map/index.html", "title": "完整的流程圖展示"},
        {"type": "link", "label": "面試", "href": "portfolio-pack/interview.html", "title": "帶作品集去面試"},
        {"type": "link", "label": "換內容", "href": "content-packs/index.html", "title": "換一套內容：8 組題目包"},
    ])
    stale = [k for k in (_CONCEPT_MAP or {}) if not k.startswith("_") and k not in _CONCEPT_MAP_USED]
    if stale:
        fail(f"concept-map.json 有對不到任何講義頁的鍵：{stale}")
    write_shared_assets(out_dir, theme)
    write_course_ux(out_dir, course_map, extras_map)
    build_home(cfg, manifest, out_dir, theme, built, opened, extras)
    print(f"輸出到：{out_dir}")
    print(f"{'檔案':<22}{'圖片':>4}{'大小':>10}  來源")  # 每頁都已注入本課密碼關卡
    for f, stem, nimg, size in report:
        print(f"{f:<22}{nimg:>4}{size/1024:>8.0f}KB  {stem}")
    print(f"index.html（課程首頁）")
    print(f"共 {len(report)} 頁，{sum(r[2] for r in report)} 張圖，<main> 內容逐頁比對與來源一致；"
          f"含首頁 {len(report) + 1} 頁各注入 1 個密碼關卡（{GATE_KEY}）。")


if __name__ == "__main__":
    main()
