# Contrato do Pacote completo
Só quando pedido de forma explícita. Dado faltante vira lacuna declarada, não motivo para omitir arquivo. Se um arquivo obrigatório não puder ser produzido, a entrega é **PARCIAL**.

## Uma base, várias saídas
1. Escrever analise_chat.md, a fonte canônica: texto, tabelas, decisões, premissas, conclusão e legendas, sem bastidores nem dado privado. IDs Exx, Fxx, Axx, Dxx, Rxx, Txx; valores e premissas em JSON/CSV auditável.
2. Gerar todos os arquivos a partir dela, sem reescrever a análise a cada formato. No chat, apresentar a decisão, os achados e os links; dizer que é um resumo e que a análise integral está no PDF 01.
   PDFs e Word saem de scripts/gerar_documentos.py (ferramentas-pacote.md).
3. O PDF 01 traz a análise canônica inteira, não um resumo. Executivo e técnico são documentos distintos, não cópias renomeadas.
4. Fonte, data de corte e status (observado/simulado/pendente) ficam junto às conclusões.

## Arquivos
| ID | Arquivo | Função |
|---|---|---|
| chat_fonte | analise_chat.md | análise canônica |
| chat_pdf | 01_Analise_Completa_Chat.pdf | mesma análise em PDF |
| executivo_pdf | 02_Relatorio_Executivo.pdf | decisão, história, impactos, próximo passo |
| tecnico_pdf | 03_Estudo_Tecnico.pdf | caderno completo, junta e rastreabilidade |
| tecnico_docx | 04_Estudo_Tecnico.docx | mesmo conteúdo técnico, editável |
| simulador | 05_Simulador.xlsx | entradas, cálculo, conciliação, lacunas e fontes; sem números, matriz editável |
| infografico | 06_Infografico.png | síntese executiva |
| fluxo | 07_Fluxo_Responsaveis.png | quem faz o quê, em que ordem e onde trava |
| mapa | 08_Mapa_Rastreabilidade.png | evidência → regra → impacto → controle/teste |
| xml_zip | 09_XMLs_Homologacao.zip | só se autorizado; fictício, com manifesto, não transmitir |
| plano | 10_Plano_de_Acao.xlsx | prioridade, dono, dependência, prazo proposto, aceite e status |
| qualidade_pdf | 11_Controle_de_Qualidade.pdf | verificações feitas e limites; não afirmar a validação final, que ocorre depois do ZIP |
| bundle | Reforma_Tributaria_360_Entrega.zip | todos os artefatos e o manifesto, sem incluir a si próprio |

Os três PNGs são arquivos independentes, com links individuais.

## Verificar antes de concluir
1. Abrir e renderizar cada arquivo; revisar pela seção 5 de entregaveis.md.
2. Refazer o cálculo de forma independente; alterar uma premissa na planilha, ver o efeito e restaurar.
3. Comparar fonte × PDF 01 e DOCX × PDF técnico por seção e número. Marcador automático não prova equivalência.
4. Copiar assets/manifesto_entrega_v3.json; preencher caminhos relativos e ao menos quatro marcadores distintos, de 8 caracteres ou mais, iguais na fonte e no PDF 01, incluindo a conclusão. Com XML autorizado, marcar `xml_autorizado: true` e acrescentar `xml_zip` em `arquivos`.
5. Registrar as revisões manuais (documentos, cada PNG, planilha, cálculos/fontes, privacidade, ações e debate) com PASS, PENDENTE, FALHA ou N/A e evidência. O verificador só libera com PASS e evidência de 12 caracteres ou mais em todas; qualquer outro status resulta em ENTREGA PARCIAL. Não simular PASS.
6. `python scripts/validar_entrega.py pasta/manifesto.json --out pasta/resultado_validacao.json --pre-zip`; montar o ZIP com o manifesto; repetir sem `--pre-zip`, com outro `--out`. O resultado final fica fora do ZIP. Se falhar, corrigir e refazer.

## Entrega não é liberação fiscal
Pacote íntegro pode conter lacuna de dado, enquadramento condicional, XSD ou ERP não executado, desde que declarados e no plano. Isso nunca significa pronto para produção. Script não substitui validação fiscal habilitada.
