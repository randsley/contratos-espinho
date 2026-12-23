"""Importa a consulta semanal, refaz a pagina e publica-a, so se os dados mudaram.
Uso: python publicar.py PASTA_DA_CONSULTA
A ultima linha diz sempre o resultado: PUBLICADO, SEM ALTERACOES ou FALHOU."""
import os, subprocess, sys
import painel
D = os.path.dirname(os.path.abspath(__file__)); P = lambda *n: os.path.join(D, *n)
GERADOS = ['dados', 'docs']
AMB = {**os.environ, 'PYTHONUTF8': '1', 'GIT_TERMINAL_PROMPT': '0', 'GCM_INTERACTIVE': 'never'}

def correr(*c, t=120):
    r = subprocess.run(c, cwd=D, env=AMB, capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL, timeout=t)
    if r.returncode: raise RuntimeError(f'{" ".join(c[:3])}: {(r.stderr or r.stdout).strip()[-400:]}')
    return r.stdout.strip()
git = lambda *a: correr('git', *a)

def dados():
    """So o que interessa a quem le: contratos e IDs lidos no BASE, sem datas de extracao."""
    c, ids = {}, set()
    for a in painel.anos():
        c.update(painel.essencial(painel.ler_csv(P('dados', a, 'contratos.csv'))[1])); ids.update(painel.ler_prov(a)['ids_lidos_no_base'])
    return c, ids

def publicar(origem):
    if git('branch', '--show-current') != 'master': raise RuntimeError('o repositorio nao esta no ramo master')
    if git('status', '--porcelain'): raise RuntimeError('ha alteracoes por gravar no repositorio; nada foi tocado')
    git('fetch', '-q', 'origin', 'master')
    if git('rev-list', '--count', 'HEAD..origin/master') != '0': raise RuntimeError('o GitHub tem commits que faltam aqui; faz git pull primeiro')
    antes, ids = dados()
    try:
        correr(sys.executable, P('painel.py'), '--origem', os.path.abspath(origem))
        c, novos_ids = dados()
        sumidos = sorted(set(antes) - set(c))
        if sumidos: raise RuntimeError(f'{len(sumidos)} contratos publicados desapareceram do CSV: {", ".join(sumidos[:10])}; confirmar antes de publicar')
        mudou = (c, novos_ids) != (antes, ids)
        if mudou:
            git('add', '--', *GERADOS)
            git('commit', '-q', '-m', f'Atualiza os dados: {len(c)} contratos ({len(set(c) - set(antes))} novos)')
        else: git('checkout', '-q', '--', *GERADOS)
    except BaseException:
        # a arvore estava limpa no inicio, por isso so se desfaz o que este programa criou
        git('reset', '-q', '--', *GERADOS); git('checkout', '-q', '--', *GERADOS); git('clean', '-fdq', '--', *GERADOS); raise
    if git('rev-list', '--count', 'origin/master..HEAD') == '0': return 'SEM ALTERACOES'
    git('push', '-q', 'origin', 'master')  # tambem envia um commit que tenha ficado por enviar
    return f'PUBLICADO {git("rev-parse", "--short", "HEAD")}: {git("log", "-1", "--format=%s")}'

if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    try: print(publicar(sys.argv[1]))
    except Exception as e: print('FALHOU:', ' '.join(str(e).split())); sys.exit(1)
