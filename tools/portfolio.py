#!/usr/bin/env python3
"""Atualiza o portfólio (wallacebottacin.github.io) com os dados de tools/padrao.py.

Rotina obrigatória: sempre que a versão, o DOI ou o registro INPI de um produto mudar em
padrao.py, rode este script, confira o diff e publique o repositório do portfólio.

Uso: python3 tools/portfolio.py <pasta do portfólio> [--checar]
  --checar  só verifica se o portfólio está em dia (sai com erro se estiver defasado)
"""
import datetime, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from padrao import P

MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']

def main():
    pasta = pathlib.Path(sys.argv[1]); checar = '--checar' in sys.argv
    arq = pasta / 'index.html'; s = arq.read_text(encoding='utf-8'); orig = s
    for k, d in P.items():
        s = re.sub(r'(<span data-p="%s\.versao">)[^<]*(</span>)' % k, r'\g<1>' + d['versao'] + r'\2', s)
    defas = s != orig
    if checar:
        if defas:
            sys.exit('Portfólio defasado: rode python3 tools/portfolio.py ' + str(pasta))
        print('Portfólio em dia.'); return
    if defas:
        h = datetime.date.today()
        s = re.sub(r'Atualizado em [^<]+', f'Atualizado em {h.day} de {MESES[h.month - 1]} de {h.year}', s)
        arq.write_text(s, encoding='utf-8')
        print('Portfólio atualizado:', ', '.join(f"{d['nome']} {d['versao']}" for d in P.values()))
    else:
        print('Nada a mudar.')

if __name__ == '__main__':
    main()
