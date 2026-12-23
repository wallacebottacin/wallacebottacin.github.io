"""Testes do portfólio: identidade do autor e áreas de toque no celular. Uso: python3 tests/run_tests.py"""
import functools, http.server, json, pathlib, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'tools'))
import teste_comum as comum
from padrao import P

res = []
def check(nome, ok, det=''):
    res.append(bool(ok)); print(('  OK    ' if ok else 'FALHOU  ') + nome + ('' if ok else f'  [{det}]'))

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

s = (RAIZ / 'index.html').read_text(encoding='utf-8')
velho = 'labcoral.org/' + '#wallace'
check('sem o @id antigo do autor (páginas e geradores)', not [str(f) for f in list(RAIZ.glob('*.html')) + list((RAIZ / 'tools').glob('*.py')) if f'https://{velho}' in f.read_text(encoding='utf-8')])
g = json.loads(re.search(r'ld\+json">(.*?)</script>', s, re.S).group(1))['@graph']
p = [n for n in g if n.get('@type') == 'Person']
check('autor com o @id e a url de wallacebottacin.com.br', len(p) == 1 and p[0]['@id'] == comum.PESSOA and p[0]['url'] == 'https://wallacebottacin.com.br/', p)
apps = re.findall(r'"@id": ?"(https://wallacebottacin\.github\.io/[\w-]+/#app)"', s)
check('os quatro programas mantêm o @id', sorted(set(apps)) == sorted(f'https://wallacebottacin.github.io/{x["repo"]}/#app' for x in P.values()), apps)
check('links do Lab Coral abrem na mesma aba, como um site só', not re.search(r'<a [^>]*href="https://(?:gabinete\.)?labcoral\.org[^>]*target=', s))
check('aviso de que a página é apenas o portfólio', 'Esta página é apenas o portfólio dos programas' in s and '<span class="aqui">Portfólio</span>' in s)
for d in P.values():
    check(f'versão em dia: {d["nome"]} {d["versao"]}', d['versao'] in s)
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); base = f'http://127.0.0.1:{srv.server_address[1]}/'
    comum.toque(b, base, ['', '404.html'], check)
    for w in (320, 390, 768, 1280):
        q = b.new_page(viewport={'width': w, 'height': 800}); q.goto(base)
        check(f'sem rolagem horizontal em {w} px', q.evaluate('document.documentElement.scrollWidth <= innerWidth')); q.close()
    b.close()
print(f'\n{sum(res)}/{len(res)} testes passaram'); sys.exit(0 if all(res) else 1)
