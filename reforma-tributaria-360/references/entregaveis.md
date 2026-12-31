# Entregáveis: Parecer e Pacote completo
No modo Rápido, não usar. **Parecer:** um documento e, se houver cálculo, uma planilha; de um a três visuais, se ajudarem a decidir. **Pacote completo:** seguir também contrato-entrega-v3.md, que prevalece. Nome do arquivo do Parecer: Reforma_Tributaria_360_[caso]_AAAA-MM-DD.

## 1. Estrutura do documento
A ordem conta uma história: o que decidir, o que acontece com a nota, quanto muda, quem age. Omitir seção sem conteúdo.
1. **Capa discreta:** caso, documento, ERP, data de corte, versão e status (confirmado/condicional/pendente). O título é a conclusão do caso, não o nome da skill. O crédito vai só na última linha (sobre.md).
2. **Em 1 minuto:** pergunta, resposta, três evidências, até três ações, o que depende de confirmação e impacto.
3. **Contexto:** papéis, natureza/finalidade, UF/município, documento, ERP, dados recebidos e lacunas.
4. **Vigência do caso:** data da operação, marcos verificados com fonte, diferença entre obrigação acessória, exigibilidade e leiaute.
5. **Jornada da nota:** raias de emitente (saída) e destinatário (entrada), da proposta à conciliação, com controles e caminho de erro. AS-IS só com evidência; sem ela, chamar de hipótese (jornada-360.md).
6. **Análise fiscal e contábil:** incidência por item, base legal, cálculo, crédito, reconciliação.
7. **Valores:** ponte base → tributos → total → pagamento/crédito, quando calculável; cenários com mesma quantidade e política de preço. Diferença entre cenários não é economia.
8. **Cadastro:** um produto pode ter várias operações, logo NCM não equivale a cClassTrib; divergências, donos e saneamento.
9. **Escrituração:** passo a passo, comparação XML × pedido × cadastro, seguir/condicionar/bloquear, evidência de conclusão. Nunca simular tela de ERP.
10. **ERP:** versão, configuração verificada, origem e destino, dependências, alternativas e reversão.
11. **Objeções** da junta que mudaram ou condicionaram uma decisão.
12. **Plano:** prioridade, ação, dono sugerido, dependência, ambiente, teste (inclusive negativo) e aceite.
13. **Conclusão:** recomendação, condições, bloqueios e quem valida. Apoio à decisão, não parecer legal vinculante.
14. **Anexos:** fontes, XPath/mapping, cálculos, glossário de 5 a 10 termos usados, hashes e verificações executadas.

## 2. Planilha
Abas pertinentes, com IDs iguais aos do documento: **Leia-me** (versão, legenda, limites), **Contexto**, **Premissas_Fontes** (valor, unidade, escopo, link, status), **Itens_XML**, **Calculos** (item/tributo/cenário: esperado em fórmula, XML, ERP, diferença, tolerância, status), **Conciliacao**, **Mapping_ERP**, **Riscos_Acoes**, **Testes** e **Dashboard** só com métricas verificadas. Conforme o caso: Saneamento_Produtos, Saneamento_Parceiros, Regras_Operacao, Entrada_Saida, Impactos_Areas, Debate_Decisoes, Testes_HML.

- Fórmulas em vez de valores fixos; entradas destacadas; observado separado de simulado; coluna "não avaliado" com motivo.
- Ausente fica vazio, nunca zero. Não aplicável não é falha. Não somar grandezas incompatíveis.
- Filtros, cabeçalho congelado, unidades e status em texto. Sem macros; valor não confiável entra como texto, para evitar fórmula injetada.
- Conferir erros, totais e recálculo antes de entregar; se não houver como recalcular, declarar o teste como limitado.

## 3. Visuais: escolher pelo que revelam
Cada figura responde a uma pergunta real. Tabela não é fluxograma. No Pacote, tipicamente 7 a 10 visuais úteis; menos, se faltarem dados. Incluir, quando pertinentes: linha do tempo, raias dos dois lados, waterfall, comparativo, árvore de decisão, visual cadastral, mapa de impactos e plano. O primeiro visual mostra a operação, não uma tabela de impostos; a nota do caso tem o mesmo ID em todos.

| Visual | Pergunta que responde | Requer | Sem o dado |
|---|---|---|---|
| Linha do tempo | o que muda e quando? | fonte oficial por data | marco "a confirmar" |
| Raias saída/entrada | quem age em cada etapa? | fluxo real ou hipótese rotulada | fluxo proposto |
| Waterfall base→total | de onde vem o valor? | parcelas reconciliadas | esquema sem valores |
| Barras comparativas | quanto muda por nota ou item? | mesma quantidade, escala e natureza | mapa do que falta |
| Ponte financeira | é custo, crédito, margem ou caixa? | condições de crédito e valores comerciais | cenários condicionais |
| Mapa de impactos | qual área primeiro? | risco e evidência definidos | qualitativo, sem nota |
| Perfil cadastral/Pareto | onde estão as falhas? | extração, chaves, denominador | plano de coleta |
| Árvore de decisão | o que o escriturador faz? | condições verificadas, inclusive "não sei" | bloqueio para revisão fiscal |
| Classificação | NCM → operação → CST/cClassTrib → cálculo | fontes e contexto | exemplo hipotético |
| Causa e efeito | por que falhou? | causas candidatas, evidência × hipótese | teste de uma variável por vez |
| Rastreabilidade | de onde saiu cada decisão? | evidência → regra → efeito → controle/teste | trilha pendente |
| Roadmap | em que ordem? | ações, donos, dependências | fases sem data inventada |

## 4. Os três PNGs do Pacote
Gerar com scripts/gerar_paineis_v3.py (ferramentas-pacote.md) e revisar palavra por palavra. O script exige três destaques e três ações, o fluxo por área e três trilhas.
- **06_Infografico:** uma página com números conciliados ou lacunas, decisão e ações; data e hipótese junto do dado.
- **07_Fluxo_Responsaveis:** uma faixa por área (2 a 5), de 3 a 10 etapas em ordem e a frase "onde o processo trava". A ordem e os donos têm de ser os mesmos do plano de ação. Sem evidência do processo real, chamar de proposto. Não citar tela de ERP.
- **08_Mapa_Rastreabilidade:** três trilhas principais com IDs e status; as demais, em anexo.

Texto exato vem de script, não de imagem generativa; ilustração não é evidência. Vista em corte (cutaway) só se pedirem.

## 5. Qualidade
- Conclusão antes da norma, parágrafos curtos, uma mensagem por figura, sigla explicada. Português em títulos, rótulos, legendas e rodapés.
- Marinho #183D54, verde #176B5B, âmbar para condicional, vermelho só para bloqueio (paleta editorial, não marca oficial). Sempre cor + texto. Sem logotipo ou selo oficial.
- Corpo de 11 pt, gráficos e rodapé de 9 a 10 pt; imagem com 180 dpi ou mais; texto alternativo e legenda.
- Número com unidade, data, denominador e "observado" ou "simulado". Mesma escala nas comparações, sem 3D nem eixo truncado que exagere.
- Todo arquivo leva só os dados mínimos autorizados; anonimizar a organização quando necessário. Nenhum dado pessoal ou preço confidencial em material de comunidade.
- Renderizar e revisar página a página: recortes, setas, links, quebras, e se documento e planilha têm os mesmos valores. Se não puder renderizar, dizer.
- **Aceite:** escriturador e controller decidem o próximo passo em até dois minutos, sem abrir anexos. Se não, refazer o resumo.
