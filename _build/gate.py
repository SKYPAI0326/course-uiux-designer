"""本課的密碼關卡：注入函式與 key／雜湊。

2026-12-13 從舊倉 SKYPAI0326/courses 的 inject_gate.py 原樣複製（GATE_TEMPLATE 與 inject()），
只留本課那一筆，讓本倉 build.py 不再依賴舊倉（待決 513A）。明文記在舊倉 _規範/課程密碼對照表.md，不進 git。
換密碼：改這裡的 GATE_HASH，重跑 build.py。
"""
import re
from pathlib import Path

GATE_KEY = "uiux_auth"
GATE_HASH = "df0e9e450c9c887ecd486a45a676911404cf86518b0589ef6ad3b0537a86a95a"

GATE_TEMPLATE = '''\
<style id="_gs">
#_gate{{position:fixed;inset:0;z-index:9999;background:#f7fafc;display:flex;align-items:center;justify-content:center;font-family:'Noto Sans TC',sans-serif}}
#_gate-box{{width:100%;max-width:340px;padding:48px 36px;background:#fcfdfe;border:1px solid #dee7ef;border-radius:6px;text-align:center}}
#_gate-title{{font-family:'Shippori Mincho',serif;font-size:1.35rem;font-weight:700;color:#344552;margin-bottom:8px}}
#_gate-sub{{font-size:.8rem;color:#586c80;margin-bottom:28px;line-height:1.7}}
#_gate-input{{width:100%;padding:10px 14px;border:1px solid #dee7ef;border-radius:6px;font-size:.95rem;font-family:inherit;background:#f7fafc;color:#344552;outline:none;text-align:center;letter-spacing:.15em;box-sizing:border-box}}
#_gate-input:focus{{border-color:#1e736b;background:#fcfdfe}}
#_gate-btn{{margin-top:12px;width:100%;padding:11px;background:#1e736b;color:#fff;border:none;border-radius:6px;font-size:.85rem;font-family:inherit;cursor:pointer;transition:background .2s}}
#_gate-btn:hover{{background:#155953}}
#_gate-err{{font-size:.76rem;color:#9a463d;margin-top:10px;min-height:16px}}
</style>
<div id="_gate">
  <div id="_gate-box">
    <div id="_gate-title">弄一下工作室</div>
    <div id="_gate-sub">課程專屬講義<br>請輸入課程密碼</div>
    <input id="_gate-input" type="password" placeholder="••••••••" autocomplete="off">
    <button id="_gate-btn" onclick="_gc()">進入課程</button>
    <div id="_gate-err"></div>
  </div>
</div>
<script>
(function(){{const K='{key}',H='{hash}';try{{if(localStorage.getItem(K)==='1')sessionStorage.setItem(K,'1')}}catch(e){{}}if(sessionStorage.getItem(K)==='1'){{var g=document.getElementById('_gate');if(g)g.style.display='none';return}}async function _gc(){{var v=document.getElementById('_gate-input').value,buf=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v)),hex=Array.from(new Uint8Array(buf)).map(b=>b.toString(16).padStart(2,'0')).join('');if(hex===H){{sessionStorage.setItem(K,'1');try{{localStorage.setItem(K,'1')}}catch(e){{}}document.getElementById('_gate').style.display='none'}}else{{document.getElementById('_gate-err').textContent='密碼錯誤，請再試一次'}}}}window._gc=_gc;document.getElementById('_gate-input').addEventListener('keydown',function(e){{if(e.key==='Enter')_gc()}})}})()</script>
'''

def inject(html_path: Path, key: str, hash_val: str) -> bool:
    """Canonical replace：偵測舊 gate 整段移除（含 style + div + script），重新注入正版。

    舊邏輯「看到 id=\"_gate\" 就 skip」會讓 placeholder / 舊版 / 雙重 gate 殘留——
    course-web-builder skill 的 placeholder bug、過去版本不同步的 dual-style 都是這樣堆積的。

    新邏輯：
      1. 移除頁內所有 <style id=\"_gs\">...</style>（可能 0..N 個）
      2. 移除頁內所有 <div id=\"_gate\">...</div>（可能 0..N 個）
      3. 移除頁內所有含 'crypto.subtle.digest' 且涉及 gate 的 <script>...</script>
      4. 在 <body> 後注入單一 canonical GATE_TEMPLATE
    """
    content = html_path.read_text(encoding="utf-8")
    original = content

    # 1. 移除舊 style block
    content = re.sub(r'<style id="_gs">[\s\S]*?</style>\s*', '', content)
    # 2. 移除舊 gate div（包含 nested div—— 用 _gate-err 當鎖點，後接 2 個閉合 </div>）
    content = re.sub(
        r'<div id="_gate">[\s\S]*?<div id="_gate-err"></div>\s*</div>\s*</div>\s*',
        '',
        content,
    )
    # 3. 移除舊 gate script（特徵：crypto.subtle.digest + sessionStorage 操作）
    content = re.sub(
        r'<script>\s*\(function\(\)\{[^<]*?crypto\.subtle\.digest[^<]*?\}\)\(\)\s*</script>\s*',
        '',
        content,
    )

    # 4. 注入正版
    gate = GATE_TEMPLATE.format(key=key, hash=hash_val)
    new_content, count = re.subn(
        r'(<body[^>]*>)',
        r'\1\n' + gate,
        content,
        count=1,
        flags=re.IGNORECASE,
    )

    if count == 0:
        print(f"  [SKIP] 找不到 <body>：{html_path.name}")
        return False

    if new_content == original:
        # 已經是 canonical，沒實際變更
        return False

    html_path.write_text(new_content, encoding="utf-8")
    return True

