"""Gera docs/index.html a partir de dados/.
Uso:
  python painel.py                  refaz a pagina com os dados que ja estao em dados/
  python painel.py --origem PASTA   copia primeiro o CSV e o estado da consulta semanal"""
import csv, json, os, re, datetime, shutil, sys
D = os.path.dirname(os.path.abspath(__file__)); P = lambda *n: os.path.join(D, *n)
COLS = ['Publicação', 'Celebração', 'ID BASE', 'Procedimento', 'Tipo', 'Objeto', 'Adjudicatário', 'Preço contratual (€)', 'Peças']
PROC = {'Concurso público': 'cp', 'Ao abrigo de acordo-quadro (art.º 258.º)': 'aq', 'Ajuste Direto Regime Geral': 'ad', 'Consulta Prévia': 'pv'}

def limpar(s):
    # o ficheiro de origem traz travessoes do Windows-1252 como caracteres de controlo
    s = re.sub('[\x80-\x9f]', lambda m: m[0].encode('latin-1').decode('cp1252', 'replace'), s)
    return re.sub(r'\s+', ' ', s).strip()

def importar(origem):
    f = os.path.join(origem, 'contratos_espinho.csv')
    with open(os.path.join(origem, 'estado.json'), encoding='utf-8') as e: E = json.load(e)
    with open(f, encoding='utf-8-sig', newline='') as e: ds = sorted(x['Publicação'] for x in csv.DictReader(e, delimiter=';'))
    if not ds: raise SystemExit(f + ' nao tem contratos')
    shutil.copyfile(f, P('dados', 'contratos_espinho.csv'))
    prov = dict(fonte='IMPIC, Portal BASE, via dados.gov.pt',
        conjunto='https://dados.gov.pt/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026',
        ficheiro=f'contratos{ds[-1][:4]}.xlsx', codigo='adjudicante NIF 501158740 (Municipio de Espinho)', periodo=[ds[0], ds[-1]],
        extraido=str(datetime.date.fromtimestamp(os.path.getmtime(f))), licenca='other-pd: Outra (Dominio Publico), como indicado em dados.gov.pt',
        ultima_leitura_base=E['ultima_base'], ids_lidos_no_base=E['comunicados'])
    with open(P('dados', 'proveniencia.json'), 'w', encoding='utf-8', newline='\n') as e: json.dump(prov, e, ensure_ascii=False, indent=1); e.write('\n')

if sys.argv[1:]:
    if len(sys.argv) != 3 or sys.argv[1] != '--origem': raise SystemExit(__doc__)
    importar(sys.argv[2])
with open(P('dados', 'contratos_espinho.csv'), encoding='utf-8-sig', newline='') as f:
    L = list(csv.DictReader(f, delimiter=';'))
if not L: raise SystemExit('contratos_espinho.csv nao tem contratos')
falta = [c for c in COLS if c not in L[0]]
if falta: raise SystemExit('faltam colunas no CSV: ' + ', '.join(falta))
R = []
for x in L:
    p = limpar(x['Procedimento'])
    if p not in PROC: raise SystemExit(f'procedimento desconhecido no contrato {x["ID BASE"]}: {p!r}; acrescentar a PROC')
    R.append(dict(d=x['Publicação'], id=x['ID BASE'], p=PROC[p], t=limpar(x['Tipo']), o=limpar(x['Objeto']).strip('"'),
                  a=limpar(x['Adjudicatário']), v=float(x['Preço contratual (€)'].replace(',', '.')),
                  u=x['Peças'] if x['Peças'].startswith('https://') else ''))
if len({r['id'] for r in R}) != len(R): raise SystemExit('IDs BASE repetidos no CSV')
anos = {r['d'][:4] for r in R}
if len(anos) != 1: raise SystemExit('o painel mostra um so ano e o CSV tem ' + ', '.join(sorted(anos)))
with open(P('dados', 'proveniencia.json'), encoding='utf-8') as f: E = json.load(f)
ids = {r['id'] for r in R}
dados = dict(ano=anos.pop(), extraido=E['extraido'],
             base=E['ultima_leitura_base'], falta=[i for i in E['ids_lidos_no_base'] if i not in ids], r=R)
with open(P('modelo.html'), encoding='utf-8') as f: m = f.read()
if m.count('/*DADOS*/') != 1: raise SystemExit('modelo.html sem o marcador /*DADOS*/')
with open(P('docs', 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(m.replace('/*DADOS*/', json.dumps(dados, ensure_ascii=False).replace('<', '\\u003c')))
print('docs/index.html:', len(R), 'contratos,', round(sum(r['v'] for r in R), 2), 'EUR')
