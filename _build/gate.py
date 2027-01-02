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
#_gate{{position:fixed;inset:0;z-index:9999;background:var(--bg,#f7fafc);display:flex;align-items:center;justify-content:center;padding:16px;font-family:'Noto Sans TC',sans-serif}}
#_gate-box{{width:100%;max-width:356px;padding:44px 32px;background:var(--card,#fcfdfe);border:1px solid var(--line,#dee7ef);border-radius:8px;text-align:center}}
#_gate-title{{font-family:var(--serif,'Noto Serif TC',serif);font-size:1.35rem;font-weight:700;color:var(--ink,#344552);margin-bottom:8px}}
#_gate-sub{{display:block;font-size:.82rem;color:var(--muted,#52667a);margin-bottom:24px;line-height:1.7}}
#_gate-field{{position:relative;display:flex;align-items:center}}
#_gate-input{{width:100%;min-height:44px;padding:10px 58px 10px 14px;border:1px solid var(--line-strong,#c2d2e0);border-radius:6px;font-size:.95rem;font-family:inherit;background:var(--bg,#f7fafc);color:var(--ink,#344552);text-align:center;letter-spacing:.15em;box-sizing:border-box}}
#_gate-input:focus-visible{{border-color:var(--accent,#1e736b);background:var(--card,#fcfdfe);outline:2px solid var(--accent,#1e736b);outline-offset:2px}}
#_gate-eye{{position:absolute;right:6px;min-height:32px;padding:4px 8px;border:1px solid var(--line,#dee7ef);border-radius:4px;background:var(--card,#fcfdfe);color:var(--muted,#52667a);font-size:.75rem;font-family:inherit;cursor:pointer}}
#_gate-eye:hover{{border-color:var(--accent,#1e736b);color:var(--accent-dark,#155953)}}
#_gate-btn{{margin-top:12px;width:100%;min-height:44px;padding:11px;background:var(--accent,#1e736b);color:var(--on-accent,#fff);border:none;border-radius:6px;font-size:.88rem;font-weight:500;font-family:inherit;cursor:pointer;transition:background .2s}}
#_gate-btn:hover{{background:var(--accent-dark,#155953)}}
#_gate-err{{font-size:.8rem;color:var(--bad,#b42318);margin-top:10px;min-height:18px}}
</style>
<div id="_gate" role="dialog" aria-modal="true" aria-labelledby="_gate-title">
  <div id="_gate-box">
    <div id="_gate-title">弄一下工作室</div>
    <label id="_gate-sub" for="_gate-input">課程專屬講義<br>請輸入課程密碼</label>
    <div id="_gate-field">
      <input id="_gate-input" type="password" placeholder="••••••••" autocomplete="current-password">
      <button id="_gate-eye" type="button" aria-label="顯示密碼" aria-pressed="false">顯示</button>
    </div>
    <button id="_gate-btn" type="button" onclick="_gc()">進入課程</button>
    <div id="_gate-err" role="alert" aria-live="polite"></div>
  </div>
</div>
<script>
(function(){{const K='{key}',H='{hash}';try{{if(localStorage.getItem(K)==='1')sessionStorage.setItem(K,'1')}}catch(e){{}}var g=document.getElementById('_gate');if(sessionStorage.getItem(K)==='1'){{if(g)g.style.display='none';return}}function _setBgInert(on){{document.body.classList.toggle('ux-scroll-lock',on);Array.prototype.forEach.call(document.body.children,function(el){{if(el===g||el.tagName==='SCRIPT'||el.tagName==='STYLE')return;if(on)el.setAttribute('inert','');else el.removeAttribute('inert')}})}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){{if(g&&g.style.display!=='none')_setBgInert(true)}});else _setBgInert(true);var inp=document.getElementById('_gate-input'),eye=document.getElementById('_gate-eye'),btn=document.getElementById('_gate-btn'),err=document.getElementById('_gate-err');if(g){{g.addEventListener('keydown',function(e){{if(e.key!=='Tab')return;var f=[inp,eye,btn].filter(Boolean);if(!f.length)return;var i=f.indexOf(document.activeElement);if(e.shiftKey){{if(i<=0){{e.preventDefault();f[f.length-1].focus()}}}}else{{if(i===-1||i>=f.length-1){{e.preventDefault();f[0].focus()}}}}}})}}if(inp){{try{{inp.focus()}}catch(e){{}}inp.addEventListener('keydown',function(e){{if(e.key==='Enter')_gc()}})}}if(eye&&inp){{eye.addEventListener('click',function(){{var show=inp.type==='password';inp.type=show?'text':'password';eye.textContent=show?'隱藏':'顯示';eye.setAttribute('aria-pressed',show?'true':'false');eye.setAttribute('aria-label',show?'隱藏密碼':'顯示密碼');inp.focus()}})}}async function _gc(){{var v=inp.value,buf=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v)),hex=Array.from(new Uint8Array(buf)).map(b=>b.toString(16).padStart(2,'0')).join('');if(hex===H){{sessionStorage.setItem(K,'1');try{{localStorage.setItem(K,'1')}}catch(e){{}}if(g)g.style.display='none';_setBgInert(false);var m=document.getElementById('main')||document.querySelector('h1');if(m){{if(!m.hasAttribute('tabindex'))m.setAttribute('tabindex','-1');try{{m.focus({{preventScroll:true}})}}catch(e){{}}}}}}else{{err.textContent='密碼錯誤，請再試一次';inp.focus()}}}}window._gc=_gc}})()</script>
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
        r'<div id="_gate"[^>]*>[\s\S]*?<div id="_gate-err"[^>]*></div>\s*</div>\s*</div>\s*',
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

