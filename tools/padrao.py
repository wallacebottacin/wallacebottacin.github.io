"""Padrão comum dos produtos do Lab Coral: rodapé, política de privacidade e termos de uso.

Uso: python3 padrao.py <pasta-do-repositório> <chave-do-produto>
Gera assets/css/rodape.css, privacidade/index.html, termos/index.html e imprime o HTML do rodapé
entre os marcadores <!-- rodape:inicio --> e <!-- rodape:fim --> do index.html e do 404.html.
"""
import html, os, re, sys

EMAIL = 'wallace.bottacin@ufpe.br'
ATUALIZADO = '21 de dezembro de 2026'
GH = 'https://github.com/wallacebottacin/'

P = {
    'dcn': dict(eventos='quantos projetos pedagógicos são exportados (CSV, JSON ou planilha)', nome='DCN Farmácia', repo='dcn-farmacia', versao='1.2.3', doi='10.5281/zenodo.25452062', inpi=None,
                autores='Prof. Dr. Wallace Entringer Bottacin', citar='#citar', cor='#2a7264', fundo='#f5f4f2',
                finalidade='apoiar núcleos docentes estruturantes (NDE) na adequação de projetos pedagógicos de cursos de Farmácia à Resolução CNE/CES nº 6/2017',
                local='o projeto pedagógico em edição, as preferências e o progresso das etapas',
                fonte='a Resolução CNE/CES nº 6/2017, as normas do MEC e as regras da sua instituição',
                extra_priv=['Não digite dados pessoais de estudantes ou de servidores no aplicativo. Os arquivos que você exporta ficam sob a sua guarda.'],
                extra_termos=['O DCN Farmácia não tem vínculo oficial com o Ministério da Educação, o Conselho Nacional de Educação ou o Conselho Federal de Farmácia. O projeto pedagógico é responsabilidade do NDE e da instituição que o aprova.']),
    'sos': dict(eventos='quantas consultas de produto e quantas missões de dispensação e treinos são concluídos', nome='SOS344', repo='sos344', versao='2.3.1', doi='10.5281/zenodo.25461652', inpi='BR512023000029-9',
                autores='Prof. Dr. Wallace Entringer Bottacin, Wadham Entringer Bottacin, Profa. Dra. Thaís Teles de Souza e Profa. Dra. Walleri Christini Torelli Reis',
                citar='#sobre', cor='#c5221f', fundo='#f7f7f7',
                finalidade='apoiar o ensino e a consulta sobre medicamentos sujeitos a controle especial da Portaria SVS/MS nº 344/1998',
                local='os pontos, o nível e as conquistas do modo treino e da missão de dispensação',
                fonte='a Portaria SVS/MS nº 344/1998 e suas atualizações publicadas pela Anvisa no Diário Oficial da União, além das RDC citadas em cada regra',
                extra_priv=['A leitura do código de barras usa a câmera do aparelho apenas enquanto a janela de leitura está aberta. A imagem é processada no próprio aparelho e nenhuma foto ou vídeo é gravado ou enviado.'],
                extra_termos=['As listas e as regras podem mudar a qualquer momento por ato da Anvisa. Antes de dispensar, confira a versão vigente da norma e a rotulagem do medicamento. Os casos do modo treino são fictícios.']),
    'gp': dict(eventos='quantas consultas simuladas e plantões de treino são concluídos e quantos casos são gerados ou impressos', nome='Gerador de Pacientes', repo='gerador-de-pacientes', versao='4.1.1', doi='10.5281/zenodo.25461202', inpi='BR512022003359-3',
               autores='Prof. Dr. Wallace Entringer Bottacin e Wadham Entringer Bottacin', citar='#citar', cor='#0f5c4c', fundo='#f3f0e8',
               finalidade='apoiar o ensino de semiologia, propedêutica e cuidado farmacêutico com casos clínicos fictícios',
               local='o progresso das consultas, os pontos, o nível, as medalhas, as missões, os dias de estudo, o passaporte, o mapa de competências e o personagem que você montou',
               fonte='as diretrizes clínicas vigentes, a literatura científica e a orientação do professor ou preceptor',
               extra_priv=['Os pacientes são fictícios. Não digite dados de pacientes reais em nenhum campo do aplicativo.'],
               extra_termos=['Os casos são fictícios e foram montados para ensino. Qualquer semelhança com pessoas reais é coincidência. O gabarito de problemas da farmacoterapia é uma proposta didática: casos reais exigem avaliação individual e podem ter outras respostas corretas.',
                             'O conteúdo dos casos é distribuído sob a licença Creative Commons Atribuição 4.0 (CC BY 4.0).']),
    'tan': dict(eventos='quantas atividades são sorteadas e marcadas como feitas', nome='Tente Algo Novo', repo='tente-algo-novo', versao='1.3.1', doi='10.5281/zenodo.25461041', inpi='BR512025001690-5',
                autores='Prof. Dr. Wallace Entringer Bottacin, Wadham Entringer Bottacin, Profa. Dra. Walleri Christini Torelli Reis, Profa. Dra. Thaís Teles de Souza e Profa. Dra. Ana Carolina Melchiors',
                citar='#sobre', cor='#6d5bd0', fundo='#faf7ff',
                finalidade='sugerir atividades simples que favorecem a qualidade de vida, como apoio a tratamentos não farmacológicos em saúde mental',
                local='as atividades que você incluiu, as que marcou como feitas e as já sorteadas',
                fonte='a orientação do seu profissional de saúde',
                extra_priv=['O aplicativo Android guarda as mesmas informações apenas no aparelho e não pede permissão de acesso à internet.'],
                extra_termos=['O Tente Algo Novo não é tratamento e não substitui psicoterapia, medicamentos ou acompanhamento profissional. Em sofrimento intenso ou risco de vida, procure ajuda imediata: CVV, telefone 188 (24 horas, gratuito), SAMU 192 ou o pronto-socorro mais próximo.']),
}

CSS = """/* Rodapé comum dos produtos do Lab Coral */
.rp{background:var(--rp-fundo,#f6f6f6);color:#3d3d3d;border-top:1px solid rgba(0,0,0,.08);font:14px/1.65 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;margin:0}
.rp a{color:inherit;text-decoration:underline;text-decoration-color:rgba(0,0,0,.25);text-underline-offset:2px}
/* área de toque de pelo menos 24 px, sem mexer no texto */
.rp a{padding-block:4px}
.rp a:hover{color:var(--rp-cor,#0f766e);text-decoration-color:currentColor}
.rp-in{max-width:1080px;margin:0 auto;padding:30px clamp(16px,4vw,32px) 34px}
.rp-marca{display:inline-grid;grid-template-columns:44px auto;column-gap:12px;align-items:center;text-decoration:none!important;color:inherit;margin-bottom:22px}
.rp-marca img{grid-row:1/3;width:44px;height:36px;object-fit:contain;display:block}
.rp-marca-n{grid-column:2;align-self:end;font-size:1rem;font-weight:700;line-height:1.2;color:#222}
.rp-marca-d{grid-column:2;align-self:start;font-size:.8rem;line-height:1.35;color:#666}
.rp-marca:hover .rp-marca-n{color:var(--rp-cor,#0f766e)}
.rp-cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 32px}
@media (max-width:760px){.rp-cols{grid-template-columns:1fr}}
.rp-t{font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--rp-cor,#0f766e);margin:0 0 6px}
.rp-cols p,.rp-cols ul{margin:0}
.rp-cols ul{list-style:none;padding:0}
.rp-cols li{margin:0 0 3px}
.rp-selo{display:inline-block;font-weight:700;font-size:.76rem;border:1.5px solid var(--rp-cor,#0f766e);color:var(--rp-cor,#0f766e);border-radius:6px;padding:0 6px;margin-right:4px}
.rp-links{display:flex;flex-wrap:wrap;gap:6px 18px;margin:24px 0 0;padding:16px 0 0;border-top:1px solid rgba(0,0,0,.08)}
.rp-aviso{margin:14px 0 0;font-size:.8rem;color:#666}
@media print{.rp{display:none}}
"""


def rodape(k, raiz=''):
    p = P[k]
    inpi = (f'<li><span class="rp-selo">INPI</span>Registro de Programa de Computador nº {p["inpi"]}</li>' if p['inpi']
            else '<li><span class="rp-selo">INPI</span>Pedido de registro de programa de computador em preparação</li>')
    return f'''<!-- rodape:inicio -->
<footer class="rp" style="--rp-cor:{p["cor"]};--rp-fundo:{p["fundo"]}">
  <div class="rp-in">
    <a class="rp-marca" href="https://labcoral.org/" target="_blank" rel="noopener"><img src="{raiz}assets/img/labcoral.svg" alt="" width="44" height="36"><span class="rp-marca-n">Lab Coral</span><span class="rp-marca-d">Laboratório de Saúde Digital e IA Aplicada à Clínica · UFPE</span></a>
    <div class="rp-cols">
      <div>
        <p class="rp-t">Produto</p>
        <p><strong>{p["nome"]}</strong>, versão {p["versao"]}. Desenvolvido por {p["autores"].replace("Prof. Dr. Wallace Entringer Bottacin", '<a href="https://wallacebottacin.com.br/" target="_blank" rel="noopener author">Prof. Dr. Wallace Entringer Bottacin</a>', 1)}, no Departamento de Ciências Farmacêuticas da Universidade Federal de Pernambuco (UFPE).</p>
      </div>
      <div>
        <p class="rp-t">Registro e maturidade</p>
        <ul>
          {inpi}
          <li><span class="rp-selo">TRL 9</span>Em produção e aberto ao público</li>
          <li><span class="rp-selo">DOI</span><a href="https://doi.org/{p["doi"]}" rel="noopener">{p["doi"]}</a></li>
        </ul>
      </div>
      <div>
        <p class="rp-t">Contato</p>
        <p>Parcerias, colaborações e relato de problemas: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p><a href="{GH}{p["repo"]}/issues" target="_blank" rel="noopener">Relatar problema no GitHub</a></p>
        <p>Página pessoal: <a href="https://wallacebottacin.com.br/" target="_blank" rel="noopener author">wallacebottacin.com.br</a></p>
      </div>
    </div>
    <nav class="rp-links" aria-label="Informações institucionais">
      <a href="{raiz}privacidade/">Política de privacidade</a>
      <a href="{raiz}termos/">Termos de uso e isenção de responsabilidade</a>
      <a href="{raiz or './'}{p["citar"]}">Como citar</a>
      <a href="https://wallacebottacin.github.io/">Portfólio de programas</a>
      <a href="{GH}{p["repo"]}" rel="noopener">Código-fonte</a>
      <a href="{GH}{p["repo"]}/blob/main/LICENSE" rel="noopener license">Licença GPL-3.0</a>
    </nav>
    <p class="rp-aviso">Ferramenta educacional e de apoio, de uso gratuito. Não substitui o julgamento profissional, a legislação vigente nem a avaliação por profissional de saúde.</p>
  </div>
</footer>
<!-- rodape:fim -->'''


def pagina(k, slug, titulo, descricao, secoes):
    p = P[k]
    base = f'https://wallacebottacin.github.io/{p["repo"]}/'
    corpo = '\n'.join(f'<h2>{html.escape(h)}</h2>\n' + '\n'.join(f'<p>{x}</p>' for x in ps) for h, ps in secoes)
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} · {p["nome"]}</title>
<meta name="description" content="{html.escape(descricao)}">
<link rel="canonical" href="{base}{slug}/">
<link rel="icon" href="../assets/img/{'favicon-32.png' if k == 'dcn' else 'icon-32.png'}" sizes="32x32">
<meta name="theme-color" content="{p["cor"]}">
<link rel="stylesheet" href="../assets/css/rodape.css">
<style>
body{{margin:0;background:#fff;color:#262626;font:17px/1.7 system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif}}
.topo{{border-bottom:1px solid #eee}}
.topo div{{max-width:760px;margin:0 auto;padding:14px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px}}
.topo a{{color:{p["cor"]};font-weight:600;text-decoration:none}}
main{{max-width:760px;margin:0 auto;padding:28px 20px 10px}}
h1{{font-size:clamp(1.6rem,4vw,2.2rem);line-height:1.2;margin:0 0 6px}}
h2{{font-size:1.15rem;margin:30px 0 6px}}
.data{{color:#666;font-size:.9rem;margin:0 0 20px}}
main a{{color:{p["cor"]};padding-block:4px}}
.topo a{{padding-block:4px}}
</style>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","name":"{titulo} · {p["nome"]}","url":"{base}{slug}/","inLanguage":"pt-BR","dateModified":"2026-12-21","isPartOf":{{"@id":"{base}#app"}}}}</script>
</head>
<body>
<header class="topo"><div><a href="../">← {p["nome"]}</a><a href="https://labcoral.org/" target="_blank" rel="noopener">Lab Coral · UFPE</a></div></header>
<main>
<h1>{titulo}</h1>
<p class="data">Última atualização: {ATUALIZADO}.</p>
{corpo}
</main>
{rodape(k, '../')}
</body>
</html>
'''


def privacidade(k):
    p = P[k]
    s = [
        ('Resumo', [f'O {p["nome"]} não pede cadastro, não usa cookies e não tem publicidade. Nenhum dado que você digita ou escolhe é enviado a servidores. Para medir o alcance do projeto, contamos visitas e ações de forma agregada e anônima, como explicado abaixo.']),
        ('Quem é o responsável', [f'O {p["nome"]} é mantido pelo Prof. Dr. Wallace Entringer Bottacin, no Lab Coral (Laboratório de Saúde Digital e IA Aplicada à Clínica), Departamento de Ciências Farmacêuticas da Universidade Federal de Pernambuco. Contato: <a href="mailto:{EMAIL}">{EMAIL}</a>.']),
        ('O que fica guardado no seu aparelho', [f'Para funcionar, o aplicativo guarda no armazenamento local do navegador ({html.escape("localStorage")}) {p["local"]}. Essas informações ficam só no seu aparelho e nunca são transmitidas. Para apagá-las, limpe os dados de navegação deste site nas configurações do navegador.',
                                                'Para funcionar sem internet, o aplicativo também guarda uma cópia dos próprios arquivos (páginas, estilos e dados públicos) no cache do navegador.'] + p['extra_priv']),
        ('Estatísticas de uso, agregadas e anônimas', [f'Para mostrar o alcance e o impacto do {p["nome"]}, por exemplo em relatórios à universidade e a agências de fomento, usamos o <a href="https://www.goatcounter.com/" rel="noopener">GoatCounter</a>, serviço de estatísticas de código aberto que não usa cookies.',
            f'São contados: a página visitada, o site de origem (quando houver), o tipo de navegador e de sistema, o tamanho da tela e o país ou a região, além de {p["eventos"]}. O endereço IP é usado apenas em memória, por algumas horas, para não contar a mesma visita duas vezes, e não é gravado.',
            'Não registramos o que você digita ou escolhe dentro do aplicativo, não identificamos pessoas e não cruzamos esses números com outras fontes. Os resultados são vistos só como totais (por dia, por página e por país). A base legal é o legítimo interesse do Lab Coral em avaliar e prestar contas do uso de um recurso educacional público (art. 7º, IX, da LGPD).',
            'Se o seu navegador bloqueia esse tipo de contagem, nada é registrado e o aplicativo funciona normalmente.']),
        ('Hospedagem', ['O site é hospedado no GitHub Pages, serviço da GitHub, Inc. Como qualquer servidor da internet, a GitHub registra dados técnicos das visitas, como o endereço IP, para segurança e funcionamento do serviço. Esse tratamento segue a <a href="https://docs.github.com/pt/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">Declaração de Privacidade da GitHub</a>. O Lab Coral não tem acesso a esses registros, que são diferentes das estatísticas agregadas descritas acima.']),
        ('Links para outros sites', ['As páginas têm links para o GitHub, o Zenodo, o site do Lab Coral, a página pessoal do autor e fontes oficiais. Ao abri-los, vale a política de privacidade de cada site.']),
        ('Contato por e-mail', [f'Se você escrever para {EMAIL}, seu nome, seu endereço de e-mail e o conteúdo da mensagem serão usados somente para responder e, quando for o caso, para corrigir ou melhorar o aplicativo. Essas informações não são compartilhadas com terceiros.']),
        ('Seus direitos', [f'A Lei Geral de Proteção de Dados Pessoais (Lei nº 13.709/2018) garante a você, entre outros, o direito de confirmar se há tratamento de dados, de acessá-los, de corrigi-los e de pedir a eliminação. As estatísticas de uso não identificam pessoas; por isso, o único tratamento de dados pessoais feito pelo Lab Coral é o das mensagens enviadas por e-mail. Para exercer esses direitos, escreva para <a href="mailto:{EMAIL}">{EMAIL}</a>.']),
        ('Alterações nesta política', ['Esta política pode ser atualizada quando o aplicativo mudar. A data da última atualização aparece no início da página, e o histórico completo fica no repositório público do projeto.']),
    ]
    return pagina(k, 'privacidade', 'Política de privacidade', f'Como o {p["nome"]} trata dados: sem cadastro e sem cookies, com estatísticas de uso só agregadas e anônimas; seus dados ficam no seu aparelho.', s)


def termos(k):
    p = P[k]
    s = [
        ('Finalidade', [f'O {p["nome"]} é uma ferramenta educacional e de apoio, de uso gratuito, criada para {p["finalidade"]}. Não é dispositivo médico, não presta serviço de saúde e não substitui o julgamento profissional.']),
        ('Responsabilidade de quem usa', [f'Toda decisão profissional, acadêmica ou de saúde tomada com apoio do {p["nome"]} é de responsabilidade de quem a toma. Antes de agir, confira as informações em {p["fonte"]}.'] + p['extra_termos']),
        ('Ausência de garantia', [f'O {p["nome"]} é software livre distribuído sob a <a href="{GH}{p["repo"]}/blob/main/LICENSE" rel="noopener">licença GNU GPL-3.0</a> e é fornecido "no estado em que se encontra", sem garantia de qualquer tipo, expressa ou implícita, inclusive de exatidão, atualidade, adequação a uma finalidade específica ou funcionamento ininterrupto, conforme as seções 15 e 16 da licença.']),
        ('Limitação de responsabilidade', ['Na máxima extensão permitida pela legislação brasileira, os autores, o Lab Coral e a Universidade Federal de Pernambuco não respondem por danos diretos ou indiretos decorrentes do uso, da impossibilidade de uso ou da interpretação das informações do aplicativo, nem por decisões tomadas com base nelas.']),
        ('Caráter não oficial', ['O conteúdo não representa posição oficial da Universidade Federal de Pernambuco, da Anvisa, do Ministério da Saúde, do Ministério da Educação ou de conselhos profissionais.']),
        ('Versões modificadas', [f'Qualquer pessoa pode copiar e modificar o código nos termos da licença. Versões modificadas são de inteira responsabilidade de quem as modificou e devem informar isso, conforme o termo de atribuição (<a href="{GH}{p["repo"]}/blob/main/NOTICE.md" rel="noopener">NOTICE</a>). O nome do produto e o logotipo do Lab Coral não podem ser usados como marca de versões modificadas.']),
        ('Propriedade intelectual', [(f'O programa tem Registro de Programa de Computador no Instituto Nacional da Propriedade Industrial (INPI), processo nº {p["inpi"]}. ' if p['inpi'] else 'O pedido de Registro de Programa de Computador no Instituto Nacional da Propriedade Industrial (INPI) está em preparação; a autoria está documentada pelo depósito no Zenodo. ') + f'Para citar o {p["nome"]} em trabalhos, use a referência indicada na página inicial (DOI {p["doi"]}).']),
        ('Contato', [f'Dúvidas, relatos de problemas e propostas de parceria: <a href="mailto:{EMAIL}">{EMAIL}</a>.']),
        ('Legislação aplicável', ['Estes termos seguem a legislação brasileira. Ao usar o aplicativo, você declara que leu e concorda com eles.']),
    ]
    return pagina(k, 'termos', 'Termos de uso e isenção de responsabilidade', f'Condições de uso do {p["nome"]}: ferramenta educacional gratuita, sem garantia, que não substitui o julgamento profissional.', s)


CONTAGEM = ('<!-- contagem:inicio --><script data-goatcounter="https://labcoral.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
            '<script>window.lcEvento=function(n,t){try{if(window.goatcounter&&window.goatcounter.count)window.goatcounter.count({path:n,title:t||n,event:true})}catch(e){}};</script><!-- contagem:fim -->')

def contagem(h):
    if '<!-- contagem:inicio -->' in h:
        return re.sub(r'<!-- contagem:inicio -->.*?<!-- contagem:fim -->', lambda m: CONTAGEM, h, flags=re.S)
    return h.replace('</head>', CONTAGEM + '\n</head>', 1)

def aplicar(pasta, k):
    os.makedirs(os.path.join(pasta, 'assets/css'), exist_ok=True)
    open(os.path.join(pasta, 'tests/comum.py'), 'w', encoding='utf-8').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teste_comum.py'), encoding='utf-8').read())
    open(os.path.join(pasta, 'assets/css/rodape.css'), 'w', encoding='utf-8').write(CSS)
    for slug, f in (('privacidade', privacidade), ('termos', termos)):
        os.makedirs(os.path.join(pasta, slug), exist_ok=True)
        open(os.path.join(pasta, slug, 'index.html'), 'w', encoding='utf-8').write(contagem(f(k)))
    for nome, raiz in (('index.html', ''), ('404.html', ''), ('guia/index.html', '../')):
        arq = os.path.join(pasta, nome)
        if not os.path.exists(arq):
            continue
        h = open(arq, encoding='utf-8').read()
        if '<!-- rodape:inicio -->' in h:
            h = re.sub(r'<!-- rodape:inicio -->.*?<!-- rodape:fim -->', lambda m: rodape(k, raiz), h, flags=re.S)
        open(arq, 'w', encoding='utf-8').write(contagem(h))


if __name__ == '__main__':
    aplicar(sys.argv[1], sys.argv[2])
