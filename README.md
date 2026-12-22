# Portfólio de soluções tecnológicas

Página simples que reúne os programas de computador em produção do Prof. Dr. Wallace Entringer Bottacin (Departamento de Ciências Farmacêuticas, UFPE · Lab Coral), com registro no INPI, nível de maturidade tecnológica (TRL), versão, DOI e acesso.

Publicada em https://wallacebottacin.github.io/. O site principal é https://wallacebottacin.com.br/ e o do laboratório é https://labcoral.org/.

Este repositório também mantém, na raiz do domínio `wallacebottacin.github.io`, o `robots.txt` com os sitemaps de todas as soluções e os arquivos de verificação do Google Search Console, do Bing Webmaster Tools e do IndexNow.

Soluções: [Gerador de Pacientes](https://github.com/wallacebottacin/gerador-de-pacientes) · [SOS344](https://github.com/wallacebottacin/sos344) · [Tente Algo Novo](https://github.com/wallacebottacin/tente-algo-novo) · [DCN Farmácia](https://github.com/wallacebottacin/dcn-farmacia)

## Ferramentas compartilhadas dos produtos

A pasta `tools/` guarda o padrão comum dos produtos (rodapé, páginas legais, SEO, imagem de compartilhamento) e o script que mantém este portfólio em dia.

Rotina a cada nova versão de qualquer produto:
1. Atualize a versão em `tools/padrao.py` e rode `python3 tools/padrao.py <pasta do produto> <chave>`.
2. Rode `python3 tools/portfolio.py .` neste repositório e publique o portfólio junto com o produto.

## Rotina de atualização das páginas de leitura

As páginas de leitura e o "Em resumo" de cada produto saem dos dados dos próprios aplicativos. Depois de mudar regras, listas, casos ou atividades:

1. `python3 tools/extrair.py .` lê os aplicativos e grava `tools/extraido.json`.
2. Atualize a data em `tools/conteudo.py` e `tools/seo.py`, e a versão em `tools/padrao.py`.
3. `python3 tools/padrao.py <pasta> <chave>`, `python3 tools/conteudo.py`, `python3 tools/seo.py <pasta> <chave>`.
4. Rode os testes, publique e termine com `python3 tools/portfolio.py port`.
