"""生成外层单文件阅读版：python -I tools/build_html.py [仓库目录] [输出.html]
依赖：python -m pip install Markdown beautifulsoup4 Pillow
"""
import argparse
import base64
import mimetypes
import re
from functools import lru_cache
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from PIL import Image
import markdown

ROOT = Path(__file__).resolve().parents[1]
NAME = '人体运动科学-核心精要-阅读版.html'
CSS = '''
* { box-sizing:border-box; }
html { scroll-padding-top:16px; }
body { margin:0; background:var(--reader-paper); color:var(--reader-ink); font:16px/1.75 system-ui,"Microsoft YaHei",sans-serif; }
a,summary { color:var(--reader-accent); }
button { cursor:pointer; background:var(--reader-paper); color:var(--reader-accent); font:inherit; border:1px solid var(--reader-line); border-radius:6px; padding:6px 12px; }
#side { position:fixed; inset:0 auto 0 0; width:17rem; overflow:auto; padding:20px 12px 40px; background:var(--reader-paper); border-right:1px solid var(--reader-line); }
#side strong,#side small { display:block; padding:0 8px; }
#side small { margin-bottom:16px; color:var(--reader-muted); }
#side a { display:block; text-decoration:none; padding:5px 8px; border-radius:4px; color:inherit; font-weight:600; font-size:14px; }
#side a.sec { padding-left:22px; color:var(--reader-muted); font-size:13px; font-weight:400; }
#side a:is(:hover,:focus-visible,[aria-current]) { background:var(--reader-soft); color:var(--reader-accent); }
.reader { margin-left:17rem; max-width:64rem; padding:24px clamp(24px,4vw,60px) 80px; }
.reader h1,.reader h2 { line-height:1.4; border-bottom:1px solid var(--reader-line); padding-bottom:.3em; }
.reader h1 { font-size:1.85em; } .reader h2 { font-size:1.45em; margin-top:1.8em; }
.reader blockquote,.reader details,.reader pre { margin:1em 0; padding:8px 14px; background:var(--reader-soft); border-radius:4px; }
.reader blockquote { border-left:3px solid var(--reader-line); } .reader summary { cursor:pointer; }
.reader img { display:block; margin:12px auto; } .reader sub { color:var(--reader-muted); }
#bar { display:none; } #top { position:fixed; bottom:12px; right:12px; font-size:14px; }
#progress { position:fixed; inset:0 0 auto; height:3px; background:var(--reader-accent); transform:scaleX(0); transform-origin:left; z-index:3; }
@media(max-width:840px) {
 html { scroll-padding-top:64px; } #bar { display:flex; align-items:center; gap:12px; position:sticky; top:0; padding:6px 16px; background:var(--reader-paper); border-bottom:1px solid var(--reader-line); z-index:2; font-size:14px; }
 #side { display:none; inset:49px 0 auto; width:auto; max-height:65vh; border-bottom:1px solid var(--reader-line); z-index:1; }
 #side.open { display:block; } .reader { margin:0 auto; padding:8px 16px 72px; }
}
@media print { #side,#bar,#top,#progress,#figures { display:none; } .reader { margin:0; padding:0; } .reader table { display:table; } }
'''
JS = '''
const side=document.querySelector('#side'), menu=document.querySelector('#menu');
function nav(open){side.classList.toggle('open',open);menu.setAttribute('aria-expanded',String(open));}
menu.onclick=()=>nav(!side.classList.contains('open'));
side.addEventListener('click', e=>{if(e.target.closest('a')) nav(false);});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && side.classList.contains('open')){nav(false);menu.focus();}});
window.addEventListener('hashchange',()=>nav(false));
const up=document.querySelector('#top'), progress=document.querySelector('#progress');
function position(){const h=document.documentElement; up.hidden=h.scrollTop<900; progress.style.transform=`scaleX(${h.scrollTop/Math.max(1,h.scrollHeight-h.clientHeight)})`;}
window.addEventListener('scroll',position,{passive:true});position();up.onclick=()=>window.scrollTo(0,0);
const links=new Map(Array.from(side.querySelectorAll('a'),a=>[a.hash,a]));let active;
const spy=new IntersectionObserver(entries=>{for(const e of entries){if(!e.isIntersecting)continue;active?.removeAttribute('aria-current');active=links.get('#'+e.target.id);active?.setAttribute('aria-current','location');}},{rootMargin:'0px 0px -70% 0px'});
for(const key of links.keys())spy.observe(document.getElementById(decodeURIComponent(key.slice(1))));
const figures=document.querySelector('#figures');figures.onclick=()=>{const ds=[...document.querySelectorAll('main details')],open=ds.some(d=>!d.open);ds.forEach(d=>d.open=open);figures.textContent=open?'收起全部折叠内容':'展开全部折叠内容';};
'''


def slug(text):
    return re.sub(r'\s+', '-', re.sub(r'[^\w\s-]', '', text.lower()).strip())


@lru_cache(maxsize=128)
def image_uri(path):
    mime = mimetypes.guess_type(path.name)[0]
    if not mime or not mime.startswith('image/'):
        raise ValueError(f'不支持的图片格式：{path}')
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def render(root):
    sources = [root / 'README.md', *sorted((root / 'docs').rglob('*.md'))]
    pages = {}; anchors = {}; nav = []
    keys = {p: ('intro' if i == 0 else p.relative_to(root / 'docs').with_suffix('').as_posix().replace('/', '--')) for i, p in enumerate(sources)}
    for p, key in keys.items():
        soup = BeautifulSoup(markdown.markdown(p.read_text(encoding='utf8'), extensions=['tables','fenced_code','md_in_html','sane_lists']), 'html.parser')
        pages[p] = soup
        headings = soup.find_all(re.compile('^h[1-6]$'))
        if not headings or headings[0].name != 'h1':
            raise ValueError(f'缺少一级标题：{p}')
        for i, h in enumerate(headings):
            text = h.get_text(' ', strip=True); label = slug(text); n = 1
            while (p, label) in anchors:
                n += 1; label = f'{slug(text)}-{n}'
            hid = 'ch-' + key + (f'-s{i}' if i else '')
            anchors[p, label] = hid; h['id'] = hid
            if h.name in ('h1','h2'):
                nav.append(f'<a class="{"ch" if not i else "sec"}" href="#{escape(hid)}">{escape(text if key != "intro" or i else "开篇 · 使用说明")}</a>')
        for anchor in soup.select('a[id]'):
            label = anchor['id']; hid = f'ch-{key}-anchor-{label}'
            if (p, label) in anchors: raise ValueError(f'{p.name} 有重复锚点：{label}')
            anchors[p, label] = hid; anchor['id'] = hid
        for img in soup.find_all('img', src=True):
            url = urlsplit(img['src']); path = (p.parent / unquote(url.path)).resolve()
            if url.scheme or url.netloc or not path.is_relative_to(root):
                raise ValueError(f'{p.name} 的图片不是仓库内文件：{img["src"]}')
            with Image.open(path) as image:
                width, height = image.size
            if not img.get('width'): img['width'] = str(width)
            img['style'] = f'{img.get("style", "")};aspect-ratio:auto {width}/{height}'
            img['src'] = image_uri(path); img['loading'] = 'lazy'
    for p, soup in pages.items():
        for a in soup.find_all('a', href=True):
            u = urlsplit(a['href'])
            if u.scheme or u.netloc or (u.path and not u.path.endswith('.md')): continue
            dest = ((root if u.path.startswith('/') else p.parent) / unquote(u.path).lstrip('/')).resolve() if u.path else p
            if dest not in keys: raise ValueError(f'{p.name} 的目标未收录：{a["href"]}')
            key = anchors.get((dest, unquote(u.fragment))) if u.fragment else None
            if u.fragment and not key: raise ValueError(f'{p.name} 找不到链接的锚点：{a["href"]}')
            a['href'] = '#' + (key or 'ch-' + keys[dest])
    css = (root/'reader.css').read_text(encoding='utf8') + CSS
    body = ''.join(f'<section>{s}</section>' for s in pages.values())
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>人体运动科学 · 核心精要（离线阅读版）</title><style>{css}</style></head><body>
<div id="bar"><button id="menu" aria-controls="side" aria-expanded="false">目录</button>人体运动科学 · 离线阅读版</div><nav id="side" aria-label="阅读目录"><strong>人体运动科学 · 核心精要</strong><small>离线阅读版 · 共 {len(pages)} 篇</small>{''.join(nav)}</nav>
<div id="progress"></div><main class="reader">{body}<button id="figures">展开全部折叠内容</button></main><button id="top" hidden>回到顶部 ↑</button><script>{JS}</script></body></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=ROOT)
    parser.add_argument('output', nargs='?', type=Path)
    args = parser.parse_args(); root = args.root.resolve(); out = args.output or root.parent/NAME
    if out.suffix.lower() != '.html': parser.error('输出路径应为 .html')
    try:
        page = render(root)
        with NamedTemporaryFile(dir=out.parent, delete=False, suffix='.tmp', mode='w', encoding='utf8') as tmp:
            path = Path(tmp.name); tmp.write(page)
        path.replace(out)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'生成失败：{exc}\n')
    print(out.resolve(), f'{out.stat().st_size / 2**20:.1f} MiB')


if __name__ == '__main__':
    main()
