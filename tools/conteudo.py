"""Páginas de leitura (HTML estático) e seção "Em resumo" (5W2H) dos produtos.
Os dados saem dos próprios aplicativos (extrair.py), para que texto e ferramenta nunca se contradigam.
Uso: python3 tools/conteudo.py   (na pasta de trabalho com repo/ sos/ gp/ tan/)"""
import html, json, pathlib, re, sys
AQUI = pathlib.Path(__file__).parent
sys.path.insert(0, str(AQUI))
from padrao import P, rodape, CONTAGEM
import conteudo_casos as CC
W = AQUI.parent
D = json.loads((AQUI / 'extraido.json').read_text(encoding='utf-8'))
PASTA = {'dcn': 'repo', 'sos': 'sos', 'gp': 'gp', 'tan': 'tan'}
HOJE = '2026-12-21'
HOJE_T = '21 de dezembro de 2026'
TOTAL_GP = f"{D['gp']['total']:,}".replace(',', '.')  # contado pelo motor: só combinações que o sorteio aceita
e = lambda t: html.escape(str(t), quote=False)
AUTOR = '<a href="https://wallacebottacin.com.br/" target="_blank" rel="noopener author">Prof. Dr. Wallace Entringer Bottacin</a>, Departamento de Ciências Farmacêuticas, UFPE'

CSS = """/* Páginas de leitura · geradas por tools/conteudo.py */
.lt{margin:0;background:#fff;color:#24282c;font:17px/1.7 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif}
.lt *{box-sizing:border-box}
.lt a{color:var(--c);padding-block:4px}
.lt-topo{border-bottom:3px solid var(--c);background:var(--f)}
.lt-topo div{max-width:880px;margin:0 auto;padding:12px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.lt-topo a{font-weight:650;text-decoration:none}
.lt main{max-width:880px;margin:0 auto;padding:18px 20px 30px}
.lt-mig{font-size:.88rem;color:#5b6167;margin:0 0 8px}
.lt h1{font-size:clamp(1.65rem,4.4vw,2.35rem);line-height:1.18;margin:8px 0 10px;text-wrap:balance}
.lt h2{font-size:1.4rem;line-height:1.3;margin:42px 0 10px;scroll-margin-top:16px}
.lt h3{font-size:1.08rem;margin:26px 0 4px;scroll-margin-top:16px}
.lt p,.lt ul,.lt ol{margin:0 0 14px;max-width:72ch}
.lt li{margin:0 0 6px}
.lt-data{font-size:.9rem;color:#5b6167}
.lt-resp{border-left:5px solid var(--c);background:var(--f);padding:16px 20px;margin:18px 0 22px}
.lt-resp p:last-child{margin:0}
.lt-tab{overflow-x:auto;margin:14px 0 22px;border:1px solid #dfe2e5;border-radius:8px}
.lt table{border-collapse:collapse;width:100%;font-size:.92rem;line-height:1.5}
.lt th,.lt td{text-align:left;vertical-align:top;padding:9px 12px;border-bottom:1px solid #e6e8ea}
.lt thead th{background:var(--f);font-size:.83rem}
.lt tbody tr:last-child>*{border-bottom:0}
.lt caption{caption-side:top;text-align:left;padding:10px 12px;font-weight:650;font-size:.92rem}
.lt-ir{display:inline-block;background:var(--c);color:#fff!important;text-decoration:none;font-weight:650;border-radius:8px;padding:12px 20px;margin:6px 0 10px}
.lt-aviso{font-size:.92rem;border:1px solid #dfe2e5;border-radius:8px;padding:12px 16px}
.lt-txt{white-space:pre-line}
.lt a:focus-visible,.lt [tabindex]:focus-visible{outline:3px solid var(--c);outline-offset:2px}
@media print{.lt-topo,.lt-ir{display:none}.lt{font-size:11pt}.lt-tab{overflow:visible}}
"""

def tab(cab, linhas, titulo='', rot=False):
    c = f'<caption>{e(titulo)}</caption>' if titulo else ''
    th = ''.join(f'<th scope="col">{x}</th>' for x in cab)
    tr = ''.join('<tr>' + ''.join((f'<th scope="row">{x}</th>' if i == 0 else f'<td>{x}</td>') for i, x in enumerate(l)) + '</tr>\n' for l in linhas)
    return f'<div class="lt-tab" tabindex="0" role="region" aria-label="{html.escape(titulo or "Tabela")}"><table>{c}<thead><tr>{th}</tr></thead><tbody>\n{tr}</tbody></table></div>'

def sem_tag(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))).strip()

def faq(fs): return '\n'.join(f'<h3>{e(p)}</h3>\n<p>{r}</p>' for p, r in fs)

def pagina(k, slug, titulo, desc, h1, resposta, corpo, perguntas=(), fontes=(), ir=('../', 'Abrir o aplicativo'), pai=None, tipo='Article'):
    p = P[k]; base = f'https://wallacebottacin.github.io/{p["repo"]}/'; url = base + slug + '/'
    n = slug.count('/') + 1; r = '../' * n
    mig = [(p['nome'], base)] + ([(pai[1], base + pai[0] + '/')] if pai else []) + [(h1, url)]
    ld = [{'@type': tipo, '@id': url + '#artigo', 'headline': h1[:110], 'description': desc, 'url': url, 'mainEntityOfPage': url, 'inLanguage': 'pt-BR',
           'datePublished': PUB.get((k, slug), HOJE), 'dateModified': HOJE, 'image': base + 'assets/img/og-image.png', 'isAccessibleForFree': True,
           'author': {'@type': 'Person', '@id': 'https://wallacebottacin.com.br/#person', 'name': 'Wallace Entringer Bottacin', 'url': 'https://wallacebottacin.com.br/'},
           'publisher': {'@type': 'ResearchOrganization', '@id': 'https://labcoral.org/#org', 'name': 'Lab Coral, Universidade Federal de Pernambuco', 'url': 'https://labcoral.org/'},
           'isPartOf': {'@id': base + '#app'}, 'citation': [sem_tag(x) for x in fontes]},
          {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': a, 'item': b} for i, (a, b) in enumerate(mig)]}]
    if perguntas:
        ld.append({'@type': 'FAQPage', '@id': url + '#perguntas', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': sem_tag(b)}} for a, b in perguntas]})
    trilha = ' › '.join([f'<a href="{r}">{e(p["nome"])}</a>'] + ([f'<a href="../">{e(pai[1])}</a>'] if pai else []) + [f'<span aria-current="page">{e(titulo)}</span>'])
    ic = 'favicon-32.png' if k == 'dcn' else 'icon-32.png'
    fq = f'<h2 id="perguntas">Perguntas frequentes</h2>\n{faq(perguntas)}' if perguntas else ''
    ft = '<h2 id="fontes">Fontes</h2>\n<ul>' + ''.join(f'<li>{x}</li>' for x in fontes) + '</ul>' if fontes else ''
    doc = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)} · {e(p["nome"])}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="author" content="Wallace Entringer Bottacin">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="icon" href="{r}assets/img/{ic}" sizes="32x32">
<meta name="theme-color" content="{p["cor"]}">
<meta property="og:type" content="article">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{e(p["nome"])}">
<meta property="og:title" content="{html.escape(h1)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}assets/img/og-image.png">
<meta property="article:modified_time" content="{HOJE}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{r}assets/css/leitura.css">
<link rel="stylesheet" href="{r}assets/css/rodape.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False).replace("</", "<\\/")}</script>
{CONTAGEM}
</head>
<body class="lt" style="--c:{p["cor"]};--f:{p["fundo"]}">
<header class="lt-topo"><div><a href="{r}">{e(p["nome"])}</a><a href="https://labcoral.org/" target="_blank" rel="noopener">Lab Coral · UFPE</a></div></header>
<main>
<nav class="lt-mig" aria-label="Você está em">{trilha}</nav>
<h1>{e(h1)}</h1>
<p class="lt-data">Por {AUTOR}. Atualizado em <time datetime="{HOJE}">{HOJE_T}</time>.</p>
<div class="lt-resp">{resposta}</div>
<p><a class="lt-ir" href="{r + ir[0].replace("../", "", 1) if ir[0].startswith("../") else ir[0]}">{e(ir[1])}</a></p>
{corpo}
{fq}
{ft}
</main>
{rodape(k, r)}
</body>
</html>
'''
    dest = W / PASTA[k] / slug; dest.mkdir(parents=True, exist_ok=True)
    (dest / 'index.html').write_text(doc, encoding='utf-8')
    GERADAS[k].append((slug, h1, desc))

PUB = {}
GERADAS = {k: [] for k in PASTA}

N344 = '<a href="https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/controlados/lista-substancias" rel="noopener">Anvisa, listas de substâncias sujeitas a controle especial</a> (Anexo I da Portaria SVS/MS nº 344/1998, atualização nº 102, RDC nº 1.036/2026)'
R1000 = 'BRASIL. Agência Nacional de Vigilância Sanitária. Resolução da Diretoria Colegiada nº 1.000, de 11 de dezembro de 2025, com redação das RDC nº 1.028, de 1º de junho de 2026, e nº 1.046, de 29 de outubro de 2026'
P344 = 'BRASIL. Ministério da Saúde. Secretaria de Vigilância Sanitária. Portaria nº 344, de 12 de maio de 1998, texto consolidado (Anvisalegis)'
AV344 = '<p class="lt-aviso"><strong>Confira sempre a norma vigente e a embalagem.</strong> Esta página é educacional e de apoio. As listas mudam por ato da Anvisa, e estados e municípios podem ter exigências adicionais.</p>'

# ---------------------------------------------------------------- SOS344
def sos():
    S = D['sos']; L = S['listas']
    usa = [l for l in L if not L[l].get('proibido')]
    linhas = [[f'<strong>{l}</strong> · {e(L[l]["nome"])}', e(L[l]['tipo']), e(L[l]['corNome']), e(L[l]['validade']), e(L[l]['quantidade'])] for l in usa]
    t = S['talidomida']; linhas.insert(usa.index('C3'), ['<strong>C3</strong> · Talidomida', e(t['tipo']), e(t['corNome']), e(t['validade']), e(t['quantidade'])])
    ad = [x for x in S['subs'] if x['alt'] and x['cond']]
    vistos, la = set(), []
    for x in ad:
        ch = (x['ad'], x['cond'])
        if ch in vistos: continue
        vistos.add(ch); nomes = [y['n'] for y in ad if (y['ad'], y['cond']) == ch]
        la.append([e(', '.join(nomes)), e(x['ad']), e(x['cond']), e(x['reg']['tipo']), e(x['alt'])])
    corpo = f'''<h2 id="quadro">Quadro: receituário por lista da Portaria 344/98</h2>
{tab(['Lista', 'Receituário', 'Cor', 'Validade', 'Quantidade máxima'], linhas, 'Receituário, cor, validade e quantidade por lista')}
<p>As listas D2, E e F não aparecem no quadro porque não geram receita em farmácia: a D2 reúne insumos químicos controlados pelo Ministério da Justiça e Segurança Pública, e as listas E e F trazem plantas e substâncias de uso proscrito no Brasil, com as exceções previstas nos adendos.</p>
<h2 id="adendos">Quando o adendo muda o receituário</h2>
<p>A lista sozinha não responde tudo. Os adendos no fim de cada lista mudam o documento conforme a dose, a forma farmacêutica ou a via. É aí que acontece a maior parte das dúvidas no balcão: o tramadol está na Lista A2, mas a cápsula de 50 mg sai com Receita de Controle Especial, e não com a notificação amarela.</p>
{tab(['Substância', 'Adendo', 'Condição', 'Regra geral da lista', 'Receituário quando a condição é atendida'], la, 'Adendos que mudam o receituário de medicamentos registrados')}
<h2 id="conferir">O que conferir na dispensação</h2>
<ol><li>Prazo: a validade conta da data de emissão. Na receita eletrônica, a emissão é a data da assinatura.</li>
<li>Paciente: nome e CPF (ou passaporte). Desde a RDC nº 1.000/2025, o endereço do paciente não consta mais da notificação de receita.</li>
<li>Medicamento, concentração, forma farmacêutica, quantidade em algarismos e por extenso e posologia, sem rasura.</li>
<li>Quantidade dentro do limite, ou justificativa do prescritor com CID ou diagnóstico e posologia.</li>
<li>Prescritor identificado, com conselho e UF, e assinatura. Na eletrônica, assinatura qualificada (ICP-Brasil) conferida no validador do ITI.</li>
<li>Termos obrigatórios: Lista B2, Lista C2, talidomida, lenalidomida e pomalidomida.</li>
<li>Retenção do documento e escrituração no SNGPC.</li></ol>
{AV344}'''
    q = [('Receita azul e receita amarela são a mesma coisa?', 'Não. A amarela é a Notificação de Receita "A" (Listas A1, A2 e A3), com até 30 dias de tratamento. A azul é a Notificação de Receita "B" (Lista B1, até 60 dias) ou "B2" (anorexígenos, até 30 dias; sibutramina, até 60).'),
         ('Receita controlada vale em outro estado?', 'Sim. As notificações "A", "B", "B2", a de retinoides e a Receita de Controle Especial valem em todo o território nacional. A restrição da notificação "B" ao estado de emissão deixou de existir com a RDC nº 1.000/2025.'),
         ('Qual é a validade da receita de medicamento controlado?', 'Em regra, 30 dias a partir da emissão. A talidomida tem 20 dias. Lenalidomida e pomalidomida têm 20 dias, ou 7 dias contados do teste de gravidez para quem pode engravidar.'),
         ('Ozempic, Wegovy e Mounjaro precisam de receita retida?', 'Sim. Os agonistas de GLP-1 (semaglutida, liraglutida, dulaglutida, tirzepatida e lixisenatida) não estão nas listas da Portaria 344/98, mas exigem receita em 2 vias, com retenção da 2ª via na farmácia e validade de 90 dias a partir da emissão. A regra está na RDC nº 471/2021, com a redação da RDC nº 973/2025, e na IN nº 360/2025. Antimicrobianos seguem a mesma lógica, com validade de 10 dias.'),
         ('Quantas caixas o paciente pode levar?', 'O limite é por tempo de tratamento, e não por número de caixas: 30 dias nas listas A e C2, 60 dias nas listas B1, C1 e C5, e até 6 meses para anticonvulsivantes e antiparkinsonianos da Lista C1. Para injetáveis, 5 ampolas. Acima disso, a prescrição precisa de justificativa.'),
         ('Fenobarbital é receita azul ou branca?', 'Branca. O fenobarbital está na Lista B1, mas o adendo da própria lista o sujeita à Receita de Controle Especial, em 2 vias.')]
    pagina('sos', 'receituarios', 'Tipos de receita de medicamento controlado', 'Qual receita cada lista da Portaria 344/98 exige: notificação A, B, B2, receita de controle especial, cor, validade, quantidade máxima e adendos.',
           'Tipos de receita de medicamentos controlados: cor, validade e quantidade por lista da Portaria 344/98',
           '<p>Medicamentos das <strong>Listas A1, A2 e A3</strong> exigem Notificação de Receita "A" (amarela). Os da <strong>Lista B1</strong>, Notificação "B" (azul). Os da <strong>B2</strong>, Notificação "B2" (azul). Os da <strong>C1 e C5</strong>, Receita de Controle Especial (branca, em 2 vias). Os retinoides de uso sistêmico da <strong>C2</strong>, Notificação Especial (branca). A validade é de 30 dias, exceto na Lista C3, e adendos podem trocar o documento conforme a dose ou a forma farmacêutica.</p>',
           corpo, q, [P344, N344, R1000, 'BRASIL. Anvisa. RDC nº 11/2011 (talidomida), RDC nº 50/2014 e nº 58/2007 (anorexígenos) e RDC nº 735/2022 (lenalidomida e pomalidomida)', 'BRASIL. Lei nº 9.965, de 27 de abril de 2000 (anabolizantes)'], ('../', 'Consultar um medicamento no SOS344'))

    # medicamentos A-Z
    from urllib.parse import quote
    lm = []
    for x in sorted(S['subs'], key=lambda x: re.sub(r'[^a-z]', '', x['n'].lower().translate(str.maketrans('áàâãéêíóôõúç', 'aaaaeeiooouc')))):
        exc = f'{e(x["alt"])}: {e(x["cond"])}' if x['alt'] and x['cond'] else ('Ver o adendo no aplicativo' if x['aviso'] else 'Não há')
        nm = x['reg'].get('tipo', '')
        lm.append([f'<a href="../#s={quote(x["n"])}">{e(x["n"])}</a>', x['l'], e(nm) + (f' ({e(x["reg"]["corNome"])})' if x['reg'].get('corNome') else ''), exc, e(', '.join(x['marcas'][:4])) or 'Genérico'])
    corpo = f'''<h2 id="tabela">Tabela de A a Z</h2>
<p>São {len(lm)} substâncias controladas com medicamento registrado na Anvisa. Clique no nome para ver validade, quantidade e checklist de dispensação no SOS344.</p>
{tab(['Substância', 'Lista', 'Receituário pela regra da lista', 'Exceção por adendo', 'Exemplos de marcas'], lm, 'Medicamentos controlados registrados no Brasil e receituário exigido')}
<h2 id="ler">Como ler a tabela</h2>
<p>A coluna "Receituário pela regra da lista" traz o documento exigido quando nenhuma exceção se aplica. A coluna "Exceção por adendo" mostra o que muda e em que condição. Quando a embalagem traz a frase "só pode ser vendido com retenção da receita", o documento é a Receita de Controle Especial. As marcas são exemplos de produtos registrados, sem recomendação de uso.</p>
{AV344}'''
    b1 = [x['n'] for x in S['subs'] if x['l'] == 'B1' and not x['alt']][:8]
    q = [('Zolpidem precisa de receita azul?', 'Sim. O zolpidem está na Lista B1 e exige Notificação de Receita "B" (azul), em qualquer dose.'),
         ('Tramadol precisa de receita amarela?', 'Na maioria das vezes, não. O tramadol está na Lista A2, mas as apresentações com até 100 mg por unidade posológica saem com Receita de Controle Especial, em 2 vias. Acima de 100 mg por unidade, vale a Notificação de Receita "A".'),
         ('Pregabalina e gabapentina são controladas?', 'Sim. As duas estão na Lista C1 e exigem Receita de Controle Especial, com retenção de uma via.'),
         ('Benzidamina é controlada?', 'A substância está na Lista C1, mas as pastilhas, o spray, o colutório, o gel, a pasta de dentes e a solução ginecológica estão fora do controle especial (Lista C1, adendo 7).')]
    tem = {x['n'].lower() for x in S['subs']}
    q = [a for a in q if any(m in tem for m in re.findall(r'\w+', a[0].lower()))]
    pagina('sos', 'medicamentos', 'Lista de medicamentos controlados', f'Tabela com {len(lm)} substâncias controladas registradas no Brasil: lista da Portaria 344/98, receituário exigido, exceções por adendo e marcas.',
           'Lista de medicamentos controlados no Brasil e a receita que cada um exige',
           f'<p>O Brasil tem <strong>{len(lm)} substâncias controladas com medicamento registrado</strong> na base do SOS344 (dados abertos da Anvisa, extração de 18/12/2026). A tabela mostra, para cada uma, a lista da Portaria SVS/MS nº 344/1998, o receituário exigido e a exceção prevista em adendo.</p>',
           corpo, q, [N344, P344, '<a href="https://dados.anvisa.gov.br/dados/CONSULTAS/PRODUTOS/" rel="noopener">Anvisa, dados abertos de medicamentos registrados</a>, extração de 18/12/2026'], ('../', 'Buscar pelo nome ou pelo código de barras'))

    # SNCR
    corpo = f'''<h2 id="hoje">O que vale em cada documento</h2>
{tab(['Documento', 'Em papel', 'Eletrônico até 3/3/2027', 'Eletrônico a partir de 4/3/2027'], [
 ['Notificação de Receita "A", "B", "B2", de retinoides sistêmicos e de talidomida', 'Continua válida', 'Só com número do SNCR', 'Só com número do SNCR'],
 ['Receita de Controle Especial (Listas C1 e C5 e adendos)', 'Continua válida, em 2 vias', 'Pode ser emitida sem número do SNCR', 'Número do SNCR obrigatório'],
 ['Receita sujeita à retenção (como antimicrobianos e agonistas de GLP-1)', 'Continua válida', 'Pode ser emitida sem número do SNCR', 'Número do SNCR obrigatório']], 'Exigência de número do SNCR por documento')}
<p>Uma receita eletrônica emitida sem número até 3 de março de 2027 pode ser aceita pela farmácia durante todo o prazo de validade dela, mesmo que o paciente a apresente depois dessa data (art. 18, § 1º).</p>
<h2 id="prazos">Linha do tempo</h2>
{tab(['Data', 'O que aconteceu'], [
 ['27/5/2024', 'A RDC nº 873/2024 cria o Sistema Nacional de Controle de Receituários (SNCR).'],
 ['11/12/2025', 'A RDC nº 1.000/2025 define as regras das notificações e receitas eletrônicas.'],
 ['1º/6/2026', 'A RDC nº 1.028/2026 adia a entrega das funções eletrônicas do SNCR para até 30/9/2026.'],
 ['30/9/2026', 'Prazo para o SNCR numerar e registrar receituários eletrônicos. As notificações, que só existiam em papel, passam a ter versão eletrônica.'],
 ['29/10/2026', 'A RDC nº 1.046/2026 prorroga a transição da Receita de Controle Especial e da receita sujeita à retenção. O prazo anterior terminava em 30/10/2026.'],
 ['3/3/2027', 'Último dia para emitir essas receitas eletrônicas sem número do SNCR.'],
 ['4/3/2027', 'O número do SNCR passa a ser obrigatório em todas elas.']], 'Prazos do SNCR')}
<p><strong>Cuidado com material antigo.</strong> Textos e cartilhas produzidos antes de 29 de outubro de 2026 ainda trazem 30/10/2026 como data final. Essa data foi substituída.</p>
<h2 id="farmacia">Como a farmácia atende uma receita eletrônica</h2>
<ol><li>Confirme que o documento nasceu eletrônico. Foto, PDF escaneado ou receita de papel assinada depois no computador não são receituário eletrônico (art. 2º, parágrafo único).</li>
<li>Valide a assinatura no <a href="https://validar.iti.gov.br/" rel="noopener">validador do ITI</a>. Notificação e Receita de Controle Especial exigem assinatura qualificada (ICP-Brasil); a receita sujeita à retenção aceita também a avançada.</li>
<li>Confira a data: a emissão é a data da assinatura eletrônica (art. 12).</li>
<li>Se houver número do SNCR, confira se ele é válido e se pertence ao prescritor (art. 13, II).</li>
<li>Registre a utilização no SNCR na hora da dispensação (art. 13, III). Depois do registro, a receita não pode ser usada de novo (art. 15).</li>
<li>Guarde os registros em meio eletrônico e faça a escrituração no SNGPC.</li></ol>
<h2 id="prescritor">O que muda para quem prescreve</h2>
<ul><li>A emissão é responsabilidade exclusiva do prescritor. Clínica ou terceiro não pode emitir em nome dele (art. 6º).</li>
<li>A plataforma de prescrição precisa estar integrada ao SNCR (art. 4º).</li>
<li>A notificação eletrônica dispensa a receita que acompanha a notificação de papel (art. 9º), e a Receita de Controle Especial eletrônica não tem segunda via (art. 10).</li></ul>
{AV344}'''
    q = [('A receita de papel acabou?', 'Não. A RDC nº 1.000/2025 não extingue o receituário em papel nem obriga a prescrição eletrônica. As notificações impressas pela autoridade sanitária antes da vigência da norma podem ser usadas por prazo indeterminado (art. 19).'),
         ('A farmácia pode aceitar receita azul eletrônica?', 'Sim, desde que tenha número do SNCR e assinatura qualificada. O prazo de transição até 3/3/2027 não vale para notificações de receita.'),
         ('Foto da receita no WhatsApp vale?', 'Não. Imagem de receita de papel não é receituário eletrônico. O paciente deve apresentar o documento original em papel ou o arquivo eletrônico assinado.'),
         ('A receita eletrônica pode ser usada em mais de uma farmácia?', 'O paciente escolhe a farmácia, mas o uso é único: depois do registro no SNCR, a receita não serve para nova dispensação (art. 15).'),
         ('Lenalidomida e pomalidomida têm notificação eletrônica?', 'A RDC nº 1.000/2025 lista as notificações "A", "B", "B2", de retinoides e de talidomida (art. 2º). A notificação de lenalidomida e pomalidomida não está nessa lista.'),
         ('O que é o SNCR?', 'É o Sistema Nacional de Controle de Receituários, da Anvisa. Ele gera e distribui a numeração das receitas controladas e registra o uso de cada receita eletrônica.')]
    pagina('sos', 'receita-eletronica-sncr', 'Receita eletrônica de controlados e SNCR', 'SNCR: receita de controle especial eletrônica pode ser emitida sem número até 3/3/2027 (RDC 1.046/2026). Notificações já exigem. Prazos e passo a passo.',
           'Receita eletrônica de medicamentos controlados: o que muda com o SNCR e até quando',
           '<p><strong>Até 3 de março de 2027</strong>, a Receita de Controle Especial e a receita sujeita à retenção podem ser emitidas em meio eletrônico sem o número do SNCR. <strong>A partir de 4 de março de 2027</strong>, o número é obrigatório (RDC nº 1.046/2026). As notificações de receita eletrônicas ("A", "B", "B2", retinoides e talidomida) já dependem do número. A receita de papel continua válida.</p>',
           corpo, q, [R1000 + ' (arts. 2º a 19)', '<a href="https://site.cff.org.br/noticia/Noticias-gerais/30/10/2026/anvisa-prorroga-ate-3-3-2027-prazo-para-adaptacao-ao-sncr" rel="noopener">Conselho Federal de Farmácia, notícia sobre a prorrogação até 3/3/2027</a>, 30/10/2026', '<a href="https://www.gov.br/anvisa/pt-br/assuntos/medicamentos/controlados/sncr" rel="noopener">Anvisa, página do SNCR</a>', P344], ('../#treino', 'Treinar a dispensação com casos fictícios'))

# ---------------------------------------------------------------- Gerador
EX = {'ad5': 'Antibiótico prescrito por 7 dias e interrompido no 4º, quando a febre passou.', 'ad7': 'Continua com o corticoide oral semanas depois do fim da prescrição.', 'ad8': 'Reduziu de uma vez a dose do benzodiazepínico usado há anos.',
      'ql1': 'Comprimidos com manchas e cheiro diferente do habitual.', 'ql4': 'Embalagem com erro de grafia e sem lacre, comprada pela internet.', 'ql5': 'Emagrecedor importado sem registro na Anvisa.', 'ql6': 'Insulina que ficou congelada no transporte.',
      'dm1': 'Rótulo do manipulado com a posologia de outro paciente.', 'dm2': 'Prescrita clorpromazina e entregue clomipramina.', 'dm3': 'Prescrita levotiroxina 25 mcg e entregue a de 125 mcg.', 'dm4': 'Prescrito comprimido de liberação prolongada e entregue o de liberação imediata.', 'dm5': 'Prescrição para 30 dias atendida com quantidade para 20.', 'dm6': 'Medicamento entregue a outra pessoa com nome parecido.', 'dm7': 'Um dos itens da receita não foi entregue nem anotado.', 'dm8': 'Entrega sem a orientação de reconstituir a suspensão.',
      'cm1': 'Depois da alta, o anticoagulante de uso contínuo não consta na nova receita.', 'cm2': 'O cardiologista prescreve atenolol e o clínico, metoprolol.', 'cm4': 'Losartana 50 mg em uma receita e 100 mg em outra.', 'cm5': 'Insulina em caneta em uma receita e em frasco na outra.', 'cm6': 'Metformina uma vez ao dia em uma receita e duas vezes em outra.', 'cm7': 'Antiagregante por 6 meses em uma receita e contínuo em outra.', 'mo4': 'Exame pedido há meses e nunca avaliado.',
      're4': 'Urticária depois da primeira dose de amoxicilina.', 're5': 'Osteoporose depois de anos de prednisona.', 're6': 'Malformação associada a medicamento usado no início da gestação.', 're7': 'Ansiedade e insônia depois de parar o clonazepam de repente.', 're9': 'Criança que tomou o medicamento do avô.', 're10': 'Ingestão proposital de doses altas. Exige atendimento de urgência e apoio em saúde mental.'}
def gp():
    G = D['gp']['g']; B = D['gp']['d']; ex = {}
    for b in ('situacao', 'experiencia', 'outros'):
        for v in G[b].values():
            for x in v: ex.setdefault(x[0], []).append(x)
    nome = {c: n for g in G['grupos'] for c, n in g[2]}; iv = dict(G['interv'])
    corpo = '<h2 id="grupos">Os 7 grupos</h2>\n<ol>' + ''.join(f'<li><a href="#g-{g[0]}">{e(g[1])}</a>: {len(g[2])} problemas</li>' for g in G['grupos']) + '</ol>\n'
    for g in G['grupos']:
        ls = []
        for c, n in g[2]:
            if c in ex:
                x = sorted(ex[c], key=lambda x: (-x[3], len(x[2])))[0]; t = (f'{x[1]}: ' if x[1].lower() not in x[2].lower() else '') + x[2]
            else: t = EX[c]
            ls.append([e(n), e(t), '; '.join(e(re.sub(r' \(.*?\)$', '', iv[i])) for i in G['aceitas'].get(c, [])) or 'Conforme o caso'])
        corpo += f'<h2 id="g-{g[0]}">{e(g[1])}</h2>\n' + tab(['Problema', 'Exemplo', 'Intervenções possíveis'], ls, f'Problemas da farmacoterapia: {g[1].lower()}') + '\n'
    corpo += '<h2 id="usar">Como usar a ficha na consulta</h2><ol><li>Reúna os dados: anamnese, medicamentos em uso (como foi prescrito e como a pessoa toma), exames e parâmetros medidos.</li><li>Avalie cada medicamento quanto a necessidade, efetividade, segurança e adesão.</li><li>Percorra os 7 grupos na ordem e registre o problema, a causa e o medicamento ou a condição envolvida.</li><li>Priorize pelo risco para a pessoa e escolha a intervenção.</li><li>Combine o plano de cuidado e marque a avaliação dos resultados.</li></ol>'
    tot = len(nome)
    q = [('Problema da farmacoterapia é o mesmo que PRM?', 'Os termos são próximos. "Problema relacionado a medicamentos" (PRM) aparece em várias classificações, com critérios diferentes. A ficha usa "problemas da farmacoterapia" e cobre todo o processo, da seleção ao resultado do tratamento.'),
         ('Qual é a diferença entre interação e duplicidade terapêutica?', 'Na interação, um medicamento altera o efeito ou a concentração de outro. Na duplicidade, dois medicamentos com o mesmo princípio ativo ou da mesma classe são usados juntos sem justificativa.'),
         ('Qual é a diferença entre erro de adesão e erro de prescrição?', 'No problema de seleção e prescrição, a receita já traz a inadequação. No de administração e adesão, a receita está adequada, mas o uso é diferente do prescrito.')]
    pagina('gp', 'problemas-da-farmacoterapia', 'Problemas da farmacoterapia', f'Lista com {tot} problemas da farmacoterapia em 7 grupos, com exemplo e intervenção farmacêutica para cada um. Para consulta, aula e estágio.',
           f'Problemas da farmacoterapia: lista com {tot} tipos, exemplos e intervenções',
           f'<p>Problema da farmacoterapia é qualquer situação no uso de medicamentos que impede ou pode impedir o resultado esperado do tratamento. Esta ficha organiza <strong>{tot} problemas em 7 grupos</strong>: seleção e prescrição, administração e adesão, qualidade, dispensação ou manipulação, conciliação, monitoramento e resultados.</p>',
           corpo, q, [e(G['fonte'].replace('Ficha "Problemas da farmacoterapia"', 'Ficha "Problemas da farmacoterapia"')), 'Exemplos: gabarito do Gerador de Pacientes, com casos fictícios'], ('../#treino', 'Treinar com pacientes fictícios'))

    base = []
    for cfg, r in zip(CC.CASOS, D['casos']):
        c = cfg['c']; ts = {b: B[b][c[b]] for b in c}; tx = lambda b: e((ts[b]['t'] if isinstance(ts[b], dict) else ts[b])).strip()
        link = f'../#consulta={r["cod"]}'
        ess = [g for g in r['g'] if g['ess']]; dem = [g for g in r['g'] if not g['ess']]
        def partes(g):
            m = re.match(r'(.*?)(?: Fonte: (.*?)\.?)?$', g['e'], re.S); return m.group(1).strip(), (m.group(2) or '').strip()
        lin = lambda gs: [[e(g['alvo']), e(nome.get(g['c'], g['c'])), e(partes(g)[0]), e(partes(g)[1]) or 'Dado do próprio caso'] for g in gs]
        cd = {'f': 'Manejo pelo farmacêutico', 'e': 'Encaminhar a um serviço de saúde', 'u': 'Encaminhar com urgência'}.get(r['cd']['cod'], 'Conduta')
        par = [[e(p['rot']), e(p['val']), e(p['meta'])] for p in r['pr'] if p.get('val')]
        fts = sorted({partes(g)[1] for g in r['g'] if partes(g)[1]})
        ivs = []
        for g in ess:
            for i in G['aceitas'].get(g['c'], []):
                if i not in ivs: ivs.append(i)
        corpo = f'''<h2 id="caso">O caso</h2>
<h3>Quem é</h3><p>{tx("perfil")}</p>
<h3>História, medicamentos e exames</h3><p class="lt-txt">{tx("situacao")}</p>
<h3>Queixa de hoje</h3><p>{tx("queixa")}</p>
<h3>Experiência com a medicação</h3><p>{tx("experiencia")}</p>
<h3>Outras informações</h3><p>{tx("outros")}</p>
<h2 id="perguntas-do-caso">Antes de ver o gabarito</h2>
<ol><li>Quais parâmetros estão fora da meta para esta pessoa?</li><li>A queixa de hoje pode ser manejada na farmácia ou exige encaminhamento?</li><li>Quais são os problemas da farmacoterapia e qual deles vem primeiro?</li><li>O que você combinaria com o paciente e o que escreveria ao prescritor?</li></ol>
<h2 id="gabarito">Gabarito comentado</h2>
{tab(['Parâmetro', 'Valor', 'Meta ou referência'], par, 'Parâmetros clínicos e metas') if par else ''}
<h3>Queixa de hoje: {cd.lower()}</h3><p>{e(r["cd"]["motivo"])} {e(r["cd"].get("cuidado") or "")}</p>
<p><strong>Neste paciente:</strong> {e(cfg["nota"])}</p>
<h3>Problemas principais</h3>
{tab(['Medicamento ou condição', 'Problema', 'Por quê', 'Fonte'], lin(ess), 'Problemas principais da farmacoterapia no caso')}
''' + (f'<h3>Outros problemas para discutir</h3>\n{tab(["Medicamento ou condição", "Problema", "Por quê", "Fonte"], lin(dem), "Outros problemas da farmacoterapia no caso")}\n' if dem else '') + f'''<h3>Intervenções que respondem aos problemas principais</h3>
<ul>{''.join(f"<li>{e(iv[i])}</li>" for i in ivs)}</ul>
<p class="lt-aviso">Caso fictício, criado para ensino. O gabarito é uma proposta didática gerada pelas regras do Gerador de Pacientes e não substitui a avaliação individual nem as diretrizes vigentes. O texto pode ser usado em aula com citação da fonte (CC BY 4.0).</p>'''
        pagina('gp', 'casos-clinicos/' + cfg['slug'], 'Caso clínico: ' + cfg['curto'], f'Caso clínico fictício com gabarito comentado: {cfg["curto"]}. {len(ess)} problemas principais da farmacoterapia, condutas e fontes.',
               'Caso clínico: ' + cfg['t'], f'<p><strong>Tema:</strong> {e(cfg["tema"][0].lower() + cfg["tema"][1:])}. O caso traz {len(ess)} problemas principais da farmacoterapia, {len(dem)} para discussão e gabarito com a fonte de cada um.</p>'.replace('rNI', 'RNI'),
               corpo, (), [e(x) for x in fts], (link, 'Atender este paciente no simulador'), ('casos-clinicos', 'Casos clínicos resolvidos'))
        base.append((cfg, r, len(ess)))
    corpo = '<h2 id="casos">Casos disponíveis</h2>\n' + tab(['Caso', 'O que se aprende', 'Problemas principais'], [[f'<a href="{c["slug"]}/">{e(c["t"])}</a>', e(c['tema']), n] for c, r, n in base], 'Casos clínicos resolvidos de farmácia clínica') + '''
<h2 id="aula">Como usar em aula</h2>
<ol><li>Projete ou distribua só a parte "O caso" e as quatro perguntas.</li><li>Dê 15 minutos para a turma preencher a <a href="../problemas-da-farmacoterapia/">ficha de problemas da farmacoterapia</a>.</li><li>Compare as respostas com o gabarito e discuta o que vem primeiro.</li><li>Peça o plano de cuidado em formato SOAP e uma carta curta ao prescritor.</li></ol>
<p>Quando precisar de outros casos, o <a href="../#gerador">gerador</a> monta combinações novas por condição, idade e queixa, com gabarito e impressão em PDF.</p>'''
    q = [('Posso usar os casos na minha disciplina?', 'Sim. O conteúdo dos casos tem licença Creative Commons Atribuição 4.0: pode copiar, adaptar e distribuir, desde que cite a fonte.'),
         ('De onde vem o gabarito?', 'De um motor de regras que cruza idade, exames, comorbidades, hábitos e 104 medicamentos com diretrizes brasileiras e internacionais. Cada item mostra a fonte.'),
         ('Os pacientes são reais?', 'Não. Todos são fictícios.')]
    pagina('gp', 'casos-clinicos', 'Casos clínicos resolvidos', f'{len(base)} casos clínicos de farmácia clínica resolvidos, com gabarito comentado e fontes: diabetes, varfarina, hipotireoidismo, epilepsia, asma, DPOC.',
           'Casos clínicos de farmácia clínica resolvidos, com gabarito comentado', f'<p>São <strong>{len(base)} casos fictícios</strong> para estudar e ensinar cuidado farmacêutico. Cada um traz história, medicamentos, exames, queixa do dia e gabarito com os problemas da farmacoterapia, a justificativa e a fonte.</p>',
           corpo, q, ['Diretrizes citadas em cada caso'], ('../#consulta', 'Atender um paciente fictício'), tipo='CollectionPage')

# ---------------------------------------------------------------- DCN
def dcn():
    ppc = D['dcn']['ppc']; ps = ppc['periods']; C = [c for p in ps for c in p['courses']]
    h = lambda f: sum(c['totalHours'] for c in C if f(c))
    ele = ppc['course']['electiveTargetHours']; tot = h(lambda c: 1) + ele
    ob = h(lambda c: c['type'] == 'Obrigatória'); es = h(lambda c: c['type'] == 'Estágio'); ac = h(lambda c: c['type'] == 'ACEx'); at = h(lambda c: c['type'] == 'Atividades complementares')
    eix = [x for x in ('Cuidado em Saúde', 'Tecnologia e Inovação em Saúde', 'Gestão em Saúde')]
    baseh = h(lambda c: c['axis'] and c['type'] == 'Obrigatória')
    n = lambda v: f'{v:,}'.replace(',', '.')
    corpo = '<h2 id="resumo">Carga horária em números</h2>\n' + tab(['Componente', 'Horas', 'Exigência'], [
        ['Disciplinas obrigatórias', n(ob), '50% Cuidado, 40% Tecnologia e Inovação, 10% Gestão'], ['Estágios curriculares', n(es), 'No mínimo 20% da carga horária total'],
        ['Atividades extensionistas (ACEx)', n(ac), 'No mínimo 10% da carga horária total (Resolução CNE/CES nº 7/2018)'], ['Atividades complementares', n(at), 'Até 3% da carga horária total'], ['Eletivas', n(ele), 'Definida pelo curso'], ['Total', n(tot), 'Referência de 4.000 horas']], 'Distribuição da carga horária no PPC modelo') + '\n'
    corpo += '<h2 id="eixos">Horas por eixo de formação</h2>\n' + tab(['Eixo', 'Horas em disciplinas obrigatórias', 'Percentual'], [[x, n(h(lambda c: c['axis'] == x and c['type'] == 'Obrigatória')), f'{100 * h(lambda c: c["axis"] == x and c["type"] == "Obrigatória") / baseh:.1f}%'.replace('.', ',')] for x in eix], 'Eixos da Resolução CNE/CES nº 6/2017') + '\n<h2 id="periodos">Matriz período a período</h2>\n'
    for p in ps:
        corpo += tab(['Componente', 'Tipo', 'Eixo', 'Teórica', 'Prática', 'Total'], [[e(c['name']), e(c['type']), e(c['axis']) or 'Transversal', c.get('theoryHours') or 0, c.get('practiceHours') or 0, c['totalHours']] for c in p['courses']], f'{p["number"]}º período · {sum(c["totalHours"] for c in p["courses"])} horas') + '\n'
    corpo += '<h2 id="eletivas">Eletivas sugeridas</h2>\n<ul>' + ''.join(f'<li>{e(c["name"])} ({c["totalHours"]} h)</li>' for c in ppc['electiveBank']) + '</ul>\n<h2 id="adaptar">Como adaptar ao seu curso</h2><ol><li>Abra o DCN Farmácia e carregue o PPC modelo.</li><li>Troque nomes, cargas horárias e períodos conforme o seu projeto pedagógico.</li><li>Associe cada disciplina às competências da diretriz e acompanhe o painel de conformidade.</li><li>Baixe a planilha para discutir no NDE e a matriz para o documento final.</li></ol><p class="lt-aviso">A matriz é um exemplo para estudo e ponto de partida. A decisão curricular cabe ao Núcleo Docente Estruturante e ao colegiado de cada curso.</p>'
    q = [('Qual é a carga horária do curso de Farmácia?', 'A Resolução CNE/CES nº 6/2017 adota 4.000 horas como carga horária referencial.'),
         ('Quantas horas de estágio o curso de Farmácia precisa ter?', 'No mínimo 20% da carga horária total. Em um curso de 4.000 horas, são 800 horas. Dentro do estágio, a diretriz distribui 60% para fármacos, cosméticos, medicamentos e assistência farmacêutica, 30% para análises clínicas, genéticas e toxicológicas e alimentos e 10% para especificidades institucionais e regionais.'),
         ('Os percentuais 50, 40 e 10 valem para o curso todo?', 'Valem para a carga horária do curso, excetuados o estágio curricular e as atividades complementares.')]
    pagina('dcn', 'matriz-modelo', 'Matriz curricular modelo de Farmácia', f'Matriz curricular de Farmácia de {n(tot)} horas em 10 períodos, conforme a Resolução CNE/CES nº 6/2017: disciplinas, eixos, estágios e extensão.',
           'Matriz curricular modelo do curso de Farmácia, conforme as Diretrizes Curriculares Nacionais',
           f'<p>Este modelo tem <strong>{n(tot)} horas em {len(ps)} períodos</strong>, com {n(ob)} h de disciplinas obrigatórias, {n(es)} h de estágio, {n(ac)} h de extensão, {n(at)} h de atividades complementares e {n(ele)} h de eletivas. Segue a Resolução CNE/CES nº 6/2017, que divide a formação em Cuidado em Saúde, Tecnologia e Inovação em Saúde e Gestão em Saúde.</p>',
           corpo, q, ['BRASIL. Conselho Nacional de Educação. Câmara de Educação Superior. Resolução nº 6, de 19 de outubro de 2017 (Diretrizes Curriculares Nacionais do Curso de Farmácia)', 'BRASIL. Conselho Nacional de Educação. Câmara de Educação Superior. Resolução nº 7, de 18 de dezembro de 2018 (extensão)', '<a href="../guia/">Guia da DCN de Farmácia</a>, com os artigos comentados'], ('../', 'Abrir o PPC modelo no DCN Farmácia'))

# ---------------------------------------------------------------- Tente Algo Novo
TEMAS = [('Pessoas e vínculos', '0 14 15 20 26 35 36 44 45 48 49 52 61 65 90 98 99 100 105 110 113 119 125 127 152 153 155 165 167 173 177 178 211 217'),
         ('Ajudar alguém ou a cidade', '5 6 7 9 10 112 170 172 184 186 212'), ('Comer e cozinhar', '1 12 17 25 28 30 38 41 42 57 63 74 80 94 115 116 121 123 131 154 156 180 187 193 197 198 214 215 220'),
         ('Corpo, descanso e natureza', '2 3 16 18 22 37 43 46 54 59 62 64 72 76 77 79 88 92 97 111 117 128 146 175 181 189 208 218 222 224'),
         ('Arte, leitura, música e filmes', '8 11 13 19 23 24 29 33 34 40 47 50 53 55 60 66 68 69 82 83 89 91 101 102 103 104 106 108 118 129 132 135 137 141 142 145 150 159 164 171 179 182 183 190 195 196 207'),
         ('Casa, trabalho e organização', '27 67 70 75 78 81 93 109 114 130 134 138 140 144 147 148 157 162 191 201 203 205 209'),
         ('Diversão e lazer', '32 51 58 73 84 85 86 87 95 136 143 166 174 185 194 202 213 216 221 223')]
def tan():
    A = D['tan']; usados = set(); corpo = ''; idx = []
    grupos = [(t, [int(i) for i in s.split()]) for t, s in TEMAS]
    for _, g in grupos: assert not usados & set(g), usados & set(g); usados |= set(g)
    grupos.append(('Autoconhecimento e planos', [i for i in range(len(A)) if i not in usados]))
    for j, (t, g) in enumerate(grupos):
        idx.append(f'<li><a href="#t{j}">{e(t)}</a>: {len(g)} ideias</li>')
        corpo += f'<h2 id="t{j}">{e(t)}</h2>\n<ul>' + ''.join(f'<li>{e(A[i])}</li>' for i in g) + '</ul>\n'
    corpo = f'<h2 id="temas">Escolha por tema</h2>\n<ul>{"".join(idx)}</ul>\n' + corpo + '''<h2 id="cuidado">Como usar no cuidado em saúde</h2>
<ol><li>Converse antes sobre o que a pessoa já gostou de fazer e o que hoje parece possível.</li><li>Comece por uma atividade pequena, com dia e hora combinados.</li><li>Na consulta seguinte, pergunte como foi, sem cobrança se não deu certo.</li><li>Adapte o que não servir à saúde, à renda ou à mobilidade da pessoa.</li></ol>
<p class="lt-aviso"><strong>As ideias não são tratamento</strong> e não substituem psicoterapia, medicamentos ou acompanhamento. Em sofrimento intenso, ligue para o CVV no 188 (gratuito, 24 horas). Em emergência, SAMU 192.</p>'''
    q = [('Preciso fazer todas?', 'Não. Uma atividade por vez já basta. O aplicativo sorteia uma para você e lembra as que já foram feitas.'),
         ('Farmacêuticos e outros profissionais podem recomendar a lista?', 'Podem, como apoio ao plano de cuidado e dentro da sua atuação. O aplicativo não faz diagnóstico nem indica tratamento.')]
    pagina('tan', 'atividades', f'{len(A)} ideias de atividades', f'{len(A)} ideias simples para sair da rotina e cuidar de si, separadas por tema: pessoas, natureza, arte, comida, casa e lazer. Lista gratuita.',
           f'{len(A)} ideias de atividades simples para sair da rotina e cuidar de si',
           f'<p>Esta lista reúne <strong>{len(A)} atividades simples</strong>, a maioria gratuita e para fazer no mesmo dia, em {len(grupos)} temas. Ela foi criada por farmacêuticos e professores para apoiar a qualidade de vida e o cuidado em saúde mental, junto com o acompanhamento profissional.</p>',
           corpo, q, ['BOTTACIN, W. E. <em>et al.</em> Tente Algo Novo. Recife: Lab Coral, UFPE, 2026. Software. DOI: <a href="https://doi.org/10.5281/zenodo.25461041">10.5281/zenodo.25461041</a>'], ('../#sortear', 'Sortear uma atividade'))

# ---------------------------------------------------------------- Em resumo (5W2H) nas páginas iniciais
RES = {
 'sos': [('O que é', 'Um consultor gratuito de medicamentos controlados: informa a lista da Portaria SVS/MS nº 344/1998, o receituário exigido, a validade, a quantidade máxima e o que conferir na dispensação.'),
         ('Por que usar', 'Porque a lista sozinha não basta: adendos mudam o receituário conforme a dose e a forma farmacêutica. O SOS344 aplica essas exceções à apresentação de cada produto.'),
         ('Quem fez', 'Wallace Entringer Bottacin, Wadham Entringer Bottacin, Thaís Teles de Souza e Walleri Christini Torelli Reis. Mantido no Lab Coral, UFPE.'),
         ('Para quem', 'Farmacêuticos, estudantes e equipes de farmácia.'),
         ('Onde e quando', 'No navegador do celular ou do computador, também sem internet depois da primeira visita. Listas pela RDC nº 1.036/2026; regras revisadas em 21/12/2026.'),
         ('Como funciona', 'Digite a substância ou a marca, ou leia o código de barras. O modo treino traz casos fictícios de dispensação.'),
         ('Quanto custa', 'Nada. É software livre (GPL-3.0), sem cadastro e sem publicidade.')],
 'gp': [('O que é', f'Um simulador gratuito de consulta farmacêutica e um gerador de casos clínicos fictícios, com {TOTAL_GP} combinações possíveis e gabarito proposto.'),
        ('Por que usar', 'Para treinar raciocínio clínico com repetição e correção imediata, antes do contato com pacientes reais.'),
        ('Quem fez', 'Wallace Entringer Bottacin e Wadham Entringer Bottacin. Ficha de problemas da Profa. Thaís Teles de Souza (UFPB). Mantido no Lab Coral, UFPE.'),
        ('Para quem', 'Professores e estudantes de Farmácia, residentes e preceptores.'),
        ('Onde e quando', 'No navegador, em aula, no estágio ou em casa. Regras conferidas com diretrizes brasileiras de 2025 e 2026.'),
        ('Como funciona', 'O estudante faz a anamnese, interpreta os parâmetros, decide a conduta, marca os problemas da farmacoterapia e recebe a correção. O professor monta e imprime casos em PDF ou projeta o caso para a turma, com equipes, cronômetro e placar.'),
        ('Quanto custa', 'Nada. Código GPL-3.0 e casos CC BY 4.0, sem cadastro.')],
 'dcn': [('O que é', 'Uma ferramenta gratuita para montar ou revisar a matriz curricular de Farmácia e verificar se ela atende à Resolução CNE/CES nº 6/2017.'),
         ('Por que usar', 'A diretriz tem percentuais por eixo, mínimos de estágio e extensão e dezenas de competências. Conferir tudo em planilha é lento e sujeito a erro.'),
         ('Quem fez', 'Prof. Dr. Wallace Entringer Bottacin, no Lab Coral, UFPE.'),
         ('Para quem', 'Núcleos docentes estruturantes (NDE), coordenações e professores.'),
         ('Onde e quando', 'No navegador, na criação do curso, na reforma do PPC ou na preparação para avaliação do MEC. Os dados ficam no seu aparelho.'),
         ('Como funciona', 'Você cadastra as disciplinas, associa eixo e competências, e o painel mostra o que está conforme e o que falta. Há um PPC modelo para começar.'),
         ('Quanto custa', 'Nada. É software livre (GPL-3.0), sem cadastro.')],
 'tan': [('O que é', 'Um aplicativo gratuito que sorteia uma entre 225 atividades simples para o dia a dia.'),
         ('Por que usar', 'Para sair da rotina com um passo pequeno e possível, como apoio a cuidados não farmacológicos em saúde mental.'),
         ('Quem fez', 'Wallace e Wadham Entringer Bottacin, Walleri Christini Torelli Reis, Thaís Teles de Souza e Ana Carolina Melchiors. Mantido no Lab Coral, UFPE.'),
         ('Para quem', 'Qualquer pessoa, e profissionais de saúde que queiram sugerir atividades a quem acompanham.'),
         ('Onde e quando', 'No navegador ou no Android, a qualquer hora, também sem internet.'),
         ('Como funciona', 'Sorteie uma atividade, faça e marque. Você também pode incluir as suas.'),
         ('Quanto custa', 'Nada. Sem cadastro, sem anúncios.')]}
LER = {'sos': [('receituarios/', 'Tipos de receita por lista: cor, validade e quantidade'), ('medicamentos/', 'Lista de medicamentos controlados de A a Z'), ('receita-eletronica-sncr/', 'Receita eletrônica e SNCR: prazos até março de 2027')],
       'gp': [('casos-clinicos/', 'Casos clínicos resolvidos, com gabarito comentado'), ('problemas-da-farmacoterapia/', 'Problemas da farmacoterapia: lista com exemplos e intervenções')],
       'dcn': [('guia/', 'Guia da DCN de Farmácia, artigo por artigo'), ('matriz-modelo/', 'Matriz curricular modelo, período a período')],
       'tan': [('atividades/', 'As 225 ideias, separadas por tema')]}
ESTILO = '<style>.r5 dl{display:grid;grid-template-columns:minmax(110px,170px) 1fr;margin:14px 0 20px;font-size:1rem;line-height:1.55;text-align:left}.r5 dt,.r5 dd{margin:0;padding:10px 0;border-top:1px solid rgba(0,0,0,.12)}.r5 dt{font-weight:700;padding-right:14px}.r5 ul{padding-left:1.2em;margin:6px 0 0;text-align:left}.r5 li{margin:0 0 6px}@media(max-width:560px){.r5 dl{grid-template-columns:1fr}.r5 dd{border-top:0;padding-top:0}.r5 dt{padding-bottom:0}}</style>'
INI, FIM = '<!-- resumo:inicio -->', '<!-- resumo:fim -->'
def resumo(k):
    arq = W / PASTA[k] / 'index.html'; h = arq.read_text(encoding='utf-8')
    dl = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in RES[k]); ul = ''.join(f'<li><a href="{a}">{b}</a></li>' for a, b in LER[k])
    dentro = f'<h2 id="resumoTit"{" class=lp-h2" if k == "dcn" else ""}>{e(P[k]["nome"])} em resumo</h2><dl>{dl}</dl><h3>Para ler e consultar</h3><ul>{ul}</ul>'
    cab = {'sos': ('<section class="sec r5" id="em-resumo" aria-labelledby="resumoTit">', '</section>'), 'gp': ('<section class="sec r5" id="em-resumo" aria-labelledby="resumoTit">', '</section>'),
           'dcn': ('<section class="lp-sec r5" id="em-resumo" aria-labelledby="resumoTit"><div class="lp-in">', '</div></section>'), 'tan': ('<div class="txt r5" id="em-resumo">', '</div>')}[k]
    bloco = f'{INI}{ESTILO}{cab[0]}{dentro}{cab[1]}{FIM}'
    if INI in h: h = re.sub(re.escape(INI) + '.*?' + re.escape(FIM), lambda m: bloco, h, flags=re.S)
    else:
        anc = {'sos': '  <section id="sobre" class="sec">', 'gp': '  <section class="sec" id="perguntas"', 'dcn': '    <section class="lp-sec" id="perguntas"', 'tan': None}[k]
        if anc: assert h.count(anc) == 1, k; h = h.replace(anc, bloco + '\n' + anc)
        else: i = h.index('</section>', h.index('id="v-home"')); h = h[:i] + bloco + '\n' + h[i:]
    if k == 'gp':  # total de combinações: um número só, o do motor
        h = re.sub(r'(class="nComb">)[^<]*', lambda m: m.group(1) + TOTAL_GP, h)
        h = re.sub(r'"[^"]*combinações de casos"', f'"{TOTAL_GP} combinações de casos"', h)
    if k == 'sos':  # tabela das listas em HTML, legível sem JavaScript
        L = D['sos']['listas']
        t = '<table class="tab"><thead><tr><th>Lista</th><th>Conteúdo</th><th>Receituário</th><th>Substâncias</th></tr></thead><tbody>' + ''.join(f'<tr><td><span class="chip l-{l[0]}">{l}</span></td><td>{e(x["nome"])}</td><td>{e(x["tipo"])}</td><td class="num">{x["n"]}</td></tr>' for l, x in L.items()) + '</tbody></table>'
        h = re.sub(r'(<div id="tabListas"[^>]*>).*?(</div>)', lambda m: m.group(1) + t + m.group(2), h, flags=re.S)
    arq.write_text(h, encoding='utf-8')

def main():
    sos(); gp(); dcn(); tan()
    for k in PASTA:
        (W / PASTA[k] / 'assets/css/leitura.css').write_text(CSS, encoding='utf-8'); resumo(k)
    (AQUI / 'paginas.json').write_text(json.dumps(GERADAS, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, v in GERADAS.items(): print(k, [x[0] for x in v])
if __name__ == '__main__': main()
