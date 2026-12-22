"""Extrai, dos próprios aplicativos, os dados usados nas páginas de leitura (conteudo.py).
Uso: python3 tools/extrair.py <pasta do trabalho com repo/ sos/ gp/ tan/>  ->  tools/extraido.json"""
import functools, http.server, json, pathlib, re, socketserver, sys, threading
from playwright.sync_api import sync_playwright
W = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 and pathlib.Path(sys.argv[1]).is_dir() else '.').resolve()

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

SOS = r"""async () => {
  if (!window.SOS_EAN) await new Promise(ok => { const s = document.createElement('script'); s.src = 'assets/js/ean.js'; s.onload = ok; document.head.appendChild(s); });
  const L = SOS_LISTAS, R = SOS_REGRAS, P = SOS_PRODUTOS.p, E = SOS_EAN.e, out = { fonte: L.fonte, listas: {}, subs: [], prodData: SOS_PRODUTOS.data, eanData: SOS_EAN.data };
  const cont = {}; L.subs.forEach(s => cont[s.l] = (cont[s.l] || 0) + 1);
  Object.keys(L.listas).forEach(l => { const r = R.regra(l, []); out.listas[l] = Object.assign({ n: cont[l], nome: R.nomes[l] }, r); });
  out.talidomida = R.porChave('C3_TALIDOMIDA');
  L.subs.forEach((s, i) => {
    const ps = P.filter(p => p.i.includes(i)); if (!ps.length) return;
    const b = SOS_ENQ.enquadrar(s, null, null), c = {};
    Object.values(E).forEach(x => { const prod = x[0] >= 0 ? P[x[0]] : { p: x[1], s: x[4], i: x[3] }; if (!prod.i.includes(i)) return; const q = SOS_ENQ.enquadrar(s, prod, x[2]); const t = q.estado === 'depende' ? 'depende' : q.reg.tipo; c[t] = (c[t] || 0) + 1; });
    out.subs.push({ n: s.n, l: s.l, a: s.a, reg: b.reg, alt: b.alt ? b.alt.tipo : null, estado: b.estado, cond: b.ad ? b.ad.cond : '', ad: b.ad ? b.ad.l + ', adendo ' + b.ad.ad : '', aviso: R.avisos.filter(a => a.l === s.l && a.s.some(k => s.k.includes(k))).map(a => a.t), motivo: b.motivo, cont: c, marcas: [...new Set(ps.filter(p => p.c !== 'Genérico').map(p => p.p))].slice(0, 60), np: ps.length });
  });
  return out; }"""
GP = r"""() => ({ d: GP_DADOS, g: GP_GAB, total: GP_MOTOR.total(GP_DADOS) })"""

def main():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k, pasta, js in [('sos', 'sos', SOS), ('gp', 'gp', GP), ('tan', 'tan', '() => window.ATIVIDADES'), ('dcn', 'repo', '() => DCN_EXEMPLO')]:
            socketserver.TCPServer.allow_reuse_address = True
            s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(W / pasta)))
            threading.Thread(target=s.serve_forever, daemon=True).start()
            ctx = b.new_context(service_workers='block'); ctx.route(re.compile('goatcounter|zgo'), lambda r: r.abort())
            pg = ctx.new_page(); pg.goto(f'http://127.0.0.1:{s.server_address[1]}/'); pg.wait_for_timeout(500)
            if k == 'dcn' and pg.evaluate('typeof DCN_EXEMPLO') == 'undefined': pg.add_script_tag(url='assets/js/exemplo.js')
            out[k] = pg.evaluate(js)
            if k == 'gp':
                import conteudo_casos as C
                out['casos'] = [pg.evaluate("""c => { const m = GP_MOTOR.fatos(c); return { cod: GP_APP.codigo(c), g: GP_APP.gabarito(c), cd: GP_APP.conduta(c), pr: GP_APP.parametros(c), tfg: m.tfg, risco: m.risco_cv, pa: m.meta_pa, a1c: m.meta_hba1c }; }""", x['c']) for x in C.CASOS]
            s.shutdown()
    (pathlib.Path(__file__).parent / 'extraido.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    print({k: len(json.dumps(v)) for k, v in out.items()})
if __name__ == '__main__':
    main()
