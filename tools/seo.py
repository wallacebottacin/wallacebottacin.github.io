"""Ajustes de SEO comuns. Uso: seo.py <pasta> <chave>"""
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from padrao import P, EMAIL

pasta, k = sys.argv[1], sys.argv[2]
HOJE = '2026-12-21'
p = P[k]
base = f'https://wallacebottacin.github.io/{p["repo"]}/'
REPO_DCN = '/home/claude/work/repo/'

# Arquivos de verificação do Google Search Console e chave do IndexNow (Bing, Yandex)
for f in ('googleb6163ad39634e79b.html', 'bae65fc5bf374a7bb61f4380fa80b2e7.txt'):
    if not os.path.exists(os.path.join(pasta, f)):
        shutil.copy(REPO_DCN + f, os.path.join(pasta, f))

# Sitemap com as páginas institucionais
urls = [base] + ([base + 'guia/'] if os.path.exists(os.path.join(pasta, 'guia/index.html')) else [])
novas = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paginas.json'), encoding='utf-8'))[k]
urls += [base + x[0] + '/' for x in novas] + [base + 'privacidade/', base + 'termos/']
legais = ('privacidade/', 'termos/')
img = base + 'assets/img/og-image.png'
linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
for i, u in enumerate(urls):
    leg = u.endswith(legais)
    linhas.append(f'  <url><loc>{u}</loc><lastmod>{HOJE}</lastmod><changefreq>{"yearly" if leg else "monthly"}</changefreq><priority>{"1.0" if i == 0 else ("0.3" if leg else "0.8")}</priority>'
                  + (f'<image:image><image:loc>{img}</image:loc></image:image>' if i == 0 else '') + '</url>')
linhas.append('</urlset>')
open(os.path.join(pasta, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')

# robots.txt: tudo liberado, inclusive para buscadores de IA, com o sitemap
bots = ['*', 'Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended', 'CCBot']
open(os.path.join(pasta, 'robots.txt'), 'w', encoding='utf-8').write(
    f'# {p["nome"]} · conteúdo público; indexação e uso por assistentes de IA permitidos\n' +
    '\n'.join(f'User-agent: {b}\nAllow: /\n' for b in bots) + f'\nSitemap: {base}sitemap.xml\n')

# <head>: imagem de compartilhamento, cartão do X/Twitter e nome do site
arq = os.path.join(pasta, 'index.html')
h = open(arq, encoding='utf-8').read()
if 'og-image.png' not in h or 'og:image:width' not in h:
    h = re.sub(r'<meta property="og:image" content="[^"]*">',
               f'<meta property="og:image" content="{img}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{p["nome"]} · Lab Coral, UFPE">', h, count=1)
if 'og:site_name' not in h:
    h = h.replace('<meta property="og:type"', f'<meta property="og:site_name" content="{p["nome"]}">\n<meta property="og:type"', 1)
if 'twitter:card' not in h:
    t = re.search(r'<meta property="og:title" content="([^"]*)"', h).group(1)
    dsc = re.search(r'<meta property="og:description" content="([^"]*)"', h).group(1)
    h = h.replace('<link rel="canonical"', f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{t}">\n<meta name="twitter:description" content="{dsc}">\n<meta name="twitter:image" content="{img}">\n<link rel="canonical"', 1)
if 'name="robots"' not in h:
    h = h.replace('<link rel="canonical"', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n<link rel="canonical"', 1)
if 'hreflang' not in h:
    h = h.replace('<link rel="canonical"', f'<link rel="alternate" hreflang="pt-BR" href="{base}">\n<link rel="alternate" hreflang="x-default" href="{base}">\n<link rel="canonical"', 1)

# JSON-LD: registro no INPI, DOI, contato, editora e autores
m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', h, re.S)
# Identidade única do autor, a mesma de labcoral.org e wallacebottacin.com.br (não usar outro @id para ele)
PESSOA = 'https://wallacebottacin.com.br/#person'
txt = re.sub(r'https://(?:labcoral\.org/#(?:wallace)|wallacebottacin\.github\.io/dcn-farmacia/#autor)', PESSOA, m.group(2))
d = json.loads(txt)
app = next(n for n in d['@graph'] if 'SoftwareApplication' in (n['@type'] if isinstance(n['@type'], list) else [n['@type']]))
for papel in ('author', 'creator'):
    v = app.get(papel)
    for a in (v if isinstance(v, list) else [v] if v else []):
        if 'Wallace' in a.get('name', ''):
            a.update({'@id': PESSOA, 'url': 'https://wallacebottacin.com.br/'})
ids = [{'@type': 'PropertyValue', 'propertyID': 'DOI', 'value': p['doi']}]
if p['inpi']:
    ids.append({'@type': 'PropertyValue', 'propertyID': 'Registro de Programa de Computador no INPI', 'value': p['inpi']})
app['identifier'] = ids
app['sameAs'] = sorted(set((app.get('sameAs') if isinstance(app.get('sameAs'), list) else ([app['sameAs']] if app.get('sameAs') else [])) + [f'https://doi.org/{p["doi"]}', f'https://github.com/wallacebottacin/{p["repo"]}']))
app['softwareVersion'] = p['versao']
app['dateModified'] = HOJE
app['image'] = img
app['screenshot'] = img
app['isAccessibleForFree'] = True
app['countryOfOrigin'] = 'BR'
app['audience'] = app.get('audience') or {'@type': 'Audience', 'audienceType': 'Farmacêuticos, estudantes e docentes da área da saúde'}
app['publisher'] = {'@id': 'https://labcoral.org/#org'}
app['provider'] = {'@id': 'https://labcoral.org/#org'}
app['maintainer'] = {'@id': PESSOA}
app['additionalProperty'] = [{'@type': 'PropertyValue', 'name': 'Nível de maturidade tecnológica (TRL)', 'value': 'TRL 9: em produção e aberto ao público'}]
app['termsOfService'] = base + 'termos/'
grafo = [n for n in d['@graph'] if n.get('@id') not in ('https://labcoral.org/#org', PESSOA) and not (n.get('@type') == 'Person' and 'Wallace' in n.get('name', ''))]
grafo += [
    {'@type': 'ResearchOrganization', '@id': 'https://labcoral.org/#org', 'name': 'Lab Coral · Laboratório de Saúde Digital e IA Aplicada à Clínica',
     'url': 'https://labcoral.org/', 'logo': base + 'assets/img/labcoral.svg', 'email': EMAIL,
     'parentOrganization': {'@type': 'CollegeOrUniversity', 'name': 'Universidade Federal de Pernambuco', 'url': 'https://www.ufpe.br/'},
     'contactPoint': {'@type': 'ContactPoint', 'contactType': 'parcerias, colaborações e relato de problemas', 'email': EMAIL, 'availableLanguage': ['pt-BR', 'en']}},
    {'@type': 'Person', '@id': PESSOA, 'name': 'Wallace Entringer Bottacin', 'honorificPrefix': 'Prof. Dr.', 'email': EMAIL,
     'jobTitle': 'Professor', 'affiliation': {'@id': 'https://labcoral.org/#org'}, 'url': 'https://wallacebottacin.com.br/', 'sameAs': ['https://github.com/wallacebottacin']},
]
d['@graph'] = grafo
h = h[:m.start()] + m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3) + h[m.end():]
open(arq, 'w', encoding='utf-8').write(h)
# 404.html que repete a página inicial leva os mesmos dados estruturados
a404 = os.path.join(pasta, '404.html')
if os.path.exists(a404):
    q = open(a404, encoding='utf-8').read()
    q = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda x: x.group(1) + json.dumps(d, ensure_ascii=False) + x.group(2), q, count=1, flags=re.S)
    open(a404, 'w', encoding='utf-8').write(q)
print('ok', k)
