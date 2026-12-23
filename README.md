# Contratos do Município de Espinho

Painel interativo dos contratos públicos do Município de Espinho, feito com dados abertos.
É uma página não oficial: não pertence à Câmara Municipal nem ao IMPIC.

## Atualizar

```powershell
python painel.py --origem D:\Nigel\Downloads\base-espinho
```

Copia o CSV da consulta semanal para `dados/`, regista a proveniência e refaz `docs/index.html`.
Sem `--origem`, refaz a página com os dados que já estão em `dados/`. Só precisa de Python 3.
O programa para com uma mensagem se faltar uma coluna, se houver IDs repetidos, se aparecer um procedimento desconhecido ou se o CSV tiver mais de um ano.

## Publicar

GitHub Pages, a partir do ramo `master`, pasta `/docs`.

## Dados

- Fonte: IMPIC, Portal BASE, [Contratos Públicos em dados.gov.pt](https://dados.gov.pt/datasets/contratos-publicos-portal-base-impic-contratos-de-2012-a-2026). Licença indicada: outra (domínio público).
- Adjudicante: NIF 501158740. Período, data de extração e contratos em falta: `dados/proveniencia.json`.
- O preço contratual é o do ficheiro e não equivale a despesa paga.

## Tipo de letra

Archivo, SIL Open Font License 1.1 (`docs/fonts/OFL.txt`).

Correções: nigel.randsley@protonmail.com
