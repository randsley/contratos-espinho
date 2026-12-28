# Contratos do Município de Espinho

Painel interativo dos contratos públicos do Município de Espinho, feito com dados abertos.
É uma página não oficial: não pertence à Câmara Municipal nem ao IMPIC.

Página: https://randsley.github.io/contratos-espinho/ (ano mais recente). Cada ano tem uma página própria e permanente, por exemplo `/2026/`.

## Atualizar e publicar

```powershell
python publicar.py D:\Nigel\Downloads\base-espinho
```

É o que a consulta semanal faz no fim (`base_semanal.py`, linha `SITE:`). Reparte o CSV por ano de publicação em `dados/AAAA/`, refaz as páginas em `docs/` e só faz commit e push se os contratos ou os IDs lidos no BASE mudaram.
Para, sem publicar, se houver alterações por gravar, se o GitHub estiver à frente, se um contrato já publicado desaparecer ou se os dados tiverem um formato inesperado.

Um ano que deixe de vir no CSV fica como está. Para refazer só as páginas, por exemplo depois de mudar `modelo.html`: `python painel.py`. Só é preciso Python 3 e git.

GitHub Pages serve a pasta `/docs` do ramo `master`.

## Dados

- Fonte principal: IMPIC, Portal BASE, [Contratos Públicos em dados.gov.pt](https://dados.gov.pt/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026). Licença indicada: outra (domínio público).
- Adjudicante: NIF 501158740. Período, data de extração e contratos em falta: `dados/AAAA/proveniencia.json`.
- O ficheiro de dados abertos chega com semanas de atraso. Os contratos mais recentes são lidos diretamente no Portal BASE pela consulta semanal (coluna `Fonte`: `Portal BASE (Chrome)`), aparecem marcados na página e são substituídos pelos do ficheiro quando este os trouxer.
- O preço contratual é o do ficheiro e não equivale a despesa paga.

## Tipo de letra

Archivo, SIL Open Font License 1.1 (`docs/fonts/OFL.txt`).

Correções: nigel.randsley@protonmail.com
