"""由 office.html 產生 office-m.html（唯一來源是 office.html，不要手改手機版）。"""
from pathlib import Path
root = Path(__file__).resolve().parent.parent
s = (root / 'office.html').read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep('<body>', '<body class="mob">')
rep('href="office-m.html">📱 手機版', 'href="office.html?pc=1">💻 電腦版')
rep("if (!/[?&]pc=1/.test(location.search) && matchMedia('(max-width:600px)').matches) location.replace('office-m.html'+location.hash);\n", '')
# 手機版：手機版連結排在前面
rep("t.links.map((l,j)=>", "[...t.links].sort((a,b)=>(b.type==='m')-(a.type==='m')).map((l,j)=>")
(root / 'office-m.html').write_text(s, encoding='utf-8')
