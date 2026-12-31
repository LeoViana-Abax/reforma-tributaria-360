# Revisão semanal

Toda segunda-feira o GitHub abre uma Issue com esta lista. Tempo e responsável são definidos pela Ábax. Fechar só depois de registrar o resultado em [registro-revisoes.md](registro-revisoes.md), **mesmo se nada mudou**.

## 1. Fontes
- [ ] STF: andamento do acordo que adiou a cobrança para 01/03/2027
- [ ] Comitê Gestor do IBS e Receita Federal: comunicados e atos novos
- [ ] LC 214/2025 e regulamentos: alteração, veto ou decisão
- [ ] Portal da NF-e: versão da NT 2025.002 e cronograma por documento
- [ ] SVRS: tabela de cClassTrib. Salvar a página e gerar a cópia nova:
  `python reforma-tributaria-360/scripts/atualizar_cclasstrib.py pagina.html --data AAAA-MM-DD --out nova.csv`
- [ ] TOTVS, SAP e Senior: páginas citadas na skill

Fonte que não abriu é "não verificada", não "sem mudança".

## 2. Comunidade
- [ ] Issues novas lidas e respondidas; primeiro as de decisão fiscal errada
- [ ] Nenhum dado real publicado em Issue ou Pull Request

## 3. Se algo mudou
- [ ] Atualizar o texto e a data no topo de `references/vigencias.md`
- [ ] Atualizar `GERAIS` em `scripts/conferir_xml_rtc.py`, se a alíquota geral mudou
- [ ] Repetir os casos de teste afetados
- [ ] Atualizar CHANGELOG.md e a versão no título do SKILL.md
- [ ] Publicar a versão (docs/publicar-versao.md)

Se nada mudou e todas as fontes foram abertas, atualizar só a data no topo de `vigencias.md` e publicar uma versão de correção, para os usuários não receberem aviso de validade vencida.
