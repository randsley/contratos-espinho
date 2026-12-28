"""Gera uma pagina por ano a partir de dados/AAAA/: docs/AAAA/index.html, e docs/index.html com o ano mais recente.
Uso:
  python painel.py                  refaz as paginas com os dados que ja estao em dados/
  python painel.py --origem PASTA   reparte primeiro o CSV da consulta semanal pelos anos de publicacao
Um ano que ja nao venha no CSV fica como esta: as paginas antigas mantem-se."""
import csv, json, os, re, datetime, sys
D = os.path.dirname(os.path.abspath(__file__)); P = lambda *n: os.path.join(D, *n)
COLS = ['Publicação', 'Celebração', 'ID BASE', 'Procedimento', 'Tipo', 'Objeto', 'Adjudicatário', 'Preço contratual (€)', 'Peças']
PROC = {'Concurso público': 'cp', 'Ao abrigo de acordo-quadro (art.º 258.º)': 'aq', 'Ajuste Direto Regime Geral': 'ad', 'Consulta Prévia': 'pv'}

CONJUNTO = 'https://dados.gov.pt/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026'  # confirmado em 2026-12-23

def anos(): return sorted(a for a in os.listdir(P('dados')) if re.fullmatch(r'\d{4}', a))

def ler_csv(f):
    with open(f, encoding='utf-8-sig', newline='') as e:
        r = csv.DictReader(e, delimiter=';'); L = list(r); c = r.fieldnames or []
    falta = [x for x in COLS if x not in c]
    if falta: raise SystemExit(f'faltam colunas em {f}: ' + ', '.join(falta))
    if not L: raise SystemExit(f + ' nao tem contratos')
    ids = [x['ID BASE'] for x in L]
    if len(set(ids)) != len(ids): raise SystemExit('IDs BASE repetidos em ' + f)
    for x in L:
        try: datetime.date.fromisoformat(x['Publicação'])
        except ValueError: raise SystemExit(f'data de publicacao invalida no contrato {x["ID BASE"]}: {x["Publicação"]!r}')
    return c, L

def ler_prov(a):
    with open(P('dados', a, 'proveniencia.json'), encoding='utf-8') as e: return json.load(e)

def essencial(L): return {x['ID BASE']: {k: v for k, v in x.items() if k != 'Visto em'} for x in L}

def importar(origem):
    f = os.path.join(origem, 'contratos_espinho.csv')
    cab, L = ler_csv(f); extraido = str(datetime.date.fromtimestamp(os.path.getmtime(f)))
    with open(os.path.join(origem, 'estado.json'), encoding='utf-8') as e: E = json.load(e)
    ha = anos(); ant = {a: ler_prov(a) for a in ha}
    atribuidos = {i for p in ant.values() for i in p['ids_lidos_no_base']}
    novos_ids = [i for i in E['comunicados'] if i not in atribuidos]
    por_ano = {}
    for x in L: por_ano.setdefault(x['Publicação'][:4], []).append(x)
    ultimo = max([*por_ano, *ha]); ano_lido = E['ultima_base'][:4]
    if novos_ids and ano_lido not in {*por_ano, *ha}: ano_lido = ultimo  # ano novo ainda sem contratos no CSV
    for a, l in por_ano.items():
        p = ant.get(a, dict(ultima_leitura_base='', ids_lidos_no_base=[]))
        igual = a in ant and essencial(ler_csv(P('dados', a, 'contratos.csv'))[1]) == essencial(l)
        if igual and a != ultimo: continue  # ano fechado e sem novidades: conserva a data de extracao verdadeira
        os.makedirs(P('dados', a), exist_ok=True)
        with open(P('dados', a, 'contratos.csv'), 'w', encoding='utf-8-sig', newline='') as o:
            w = csv.DictWriter(o, cab, delimiter=';'); w.writeheader(); w.writerows(l)
        ds = sorted(x['Publicação'] for x in l)
        ant[a] = dict(fonte='IMPIC, Portal BASE, via dados.gov.pt',
            conjunto=p.get('conjunto') or CONJUNTO,  # e um so conjunto para todos os anos; endereco confirmado, nao deduzido do ano
            ficheiro=f'contratos{a}.xlsx', codigo='adjudicante NIF 501158740 (Municipio de Espinho)', periodo=[ds[0], ds[-1]],
            extraido=extraido, licenca='other-pd: Outra (Dominio Publico), como indicado em dados.gov.pt',
            ultima_leitura_base=p['ultima_leitura_base'], ids_lidos_no_base=p['ids_lidos_no_base'])
    if ano_lido in ant:
        ant[ano_lido]['ultima_leitura_base'] = E['ultima_base']
        ant[ano_lido]['ids_lidos_no_base'] = sorted({*ant[ano_lido]['ids_lidos_no_base'], *novos_ids})
    for a, p in ant.items():
        with open(P('dados', a, 'proveniencia.json'), 'w', encoding='utf-8', newline='\n') as e: json.dump(p, e, ensure_ascii=False, indent=1); e.write('\n')

def limpar(s):
    # o ficheiro de origem traz travessoes do Windows-1252 como caracteres de controlo
    s = re.sub('[\x80-\x9f]', lambda m: m[0].encode('latin-1').decode('cp1252', 'replace'), s)
    return re.sub(r'\s+', ' ', s).strip()

def dados_do_ano(a, L, todos):
    R = []
    for x in L:
        if x['Publicação'][:4] != a: raise SystemExit(f'o contrato {x["ID BASE"]} nao foi publicado em {a}')
        p = limpar(x['Procedimento'])
        if p not in PROC: raise SystemExit(f'procedimento desconhecido no contrato {x["ID BASE"]}: {p!r}; acrescentar a PROC')
        R.append(dict(d=x['Publicação'], id=x['ID BASE'], p=PROC[p], t=limpar(x['Tipo']), o=limpar(x['Objeto']).strip('"'),
                      a=limpar(x['Adjudicatário']), v=float(x['Preço contratual (€)'].replace(',', '.')),
                      u=x['Peças'] if x['Peças'].startswith('https://') else ''))
        if x.get('Fonte', '').startswith('Portal BASE'): R[-1]['b'] = 1  # lido no Portal BASE, ainda nao no ficheiro de dados abertos
    E = ler_prov(a)
    return dict(ano=a, extraido=E['extraido'], base=E['ultima_leitura_base'], falta=[i for i in E['ids_lidos_no_base'] if i not in todos], fonte=E['conjunto'], r=R)

def main(args):
    if args:
        if len(args) != 2 or args[0] != '--origem': raise SystemExit(__doc__)
        importar(args[1])
    A = anos()
    if not A: raise SystemExit('dados/ nao tem nenhum ano')
    C = {a: ler_csv(P('dados', a, 'contratos.csv'))[1] for a in A}; todos = {x['ID BASE'] for l in C.values() for x in l}
    with open(P('modelo.html'), encoding='utf-8') as f: m = f.read()
    for k in ('/*DADOS*/', '<!--ANOS-->', '{{RAIZ}}', '{{ANO}}'):
        if k not in m: raise SystemExit('modelo.html sem o marcador ' + k)
    def pagina(a, raiz):
        nav = '' if len(A) < 2 else '<nav class="anos" aria-label="Escolher o ano"><span>Ano</span>' + ''.join(
            f'<a href="{raiz}{b}/"' + (' aria-current="page"' if b == a else '') + f'>{b}</a>' for b in reversed(A)) + '</nav>'
        d = json.dumps(dados_do_ano(a, C[a], todos), ensure_ascii=False).replace('<', '\\u003c')
        return m.replace('{{RAIZ}}', raiz).replace('{{ANO}}', a).replace('<!--ANOS-->', nav).replace('/*DADOS*/', d)
    pag = {('docs', a, 'index.html'): pagina(a, '../') for a in A}; pag['docs', 'index.html'] = pagina(A[-1], '')
    for f, t in pag.items():  # so escreve depois de todas estarem prontas
        os.makedirs(os.path.dirname(P(*f)), exist_ok=True)
        with open(P(*f), 'w', encoding='utf-8', newline='\n') as e: e.write(t)
    for a in A: print(f'{a}: {len(C[a])} contratos, {sum(float(x["Preço contratual (€)"].replace(",", ".")) for x in C[a]):.2f} EUR')

if __name__ == '__main__': main(sys.argv[1:])
