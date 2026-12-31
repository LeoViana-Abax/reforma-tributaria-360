# ERP: ponto de partida para qualquer sistema
Usar quando a pergunta envolve sistema. O método é o mesmo em todos; muda onde configurar. **Não supor o ERP**: se não foi dito e muda a resposta, responder o que vale para todos e perguntar qual é, com versão. Nunca usar tela, tabela ou termo de um ERP para explicar outro.

## Até onde a skill vai em cada um
| ERP | O que há aqui | Ler também |
|---|---|---|
| TOTVS Protheus | passo a passo do Configurador de Tributos, entrada e saída, com fonte do fabricante | protheus-entrada.md, protheus-saida.md, protheus-configurador-tributos.md |
| TOTVS RM | roteiro de diagnóstico, sem passo a passo de tela | erp-totvs.md |
| SAP ECC, S/4HANA, Business One | roteiro de diagnóstico por produto, sem passo a passo de tela | erp-sap.md |
| Senior ERP XT | páginas oficiais da entrada por XML, na seção Fontes abaixo | este arquivo |
| Outro ERP ou sistema próprio | este arquivo e a documentação do fabricante | integracao-testes.md |

Dizer esse limite ao usuário quando ele pedir configuração. Fora do Protheus, abrir os links de Fontes ou buscar a documentação oficial da versão; sem ela, dar o nível lógico e marcar a tela como "a confirmar com o fabricante".

## Entrada: três formas de tratar o tributo do fornecedor
| | A. Recalcular | B. Aceitar o XML | C. Aceitar e conferir |
|---|---|---|---|
| Como funciona | o ERP calcula pelas próprias regras | o ERP grava base, alíquota e valor recebidos | como B, com conferência por item antes de lançar |
| Regras a manter | todas as combinações | menos regras de base e alíquota | iguais a B, mais as exceções |
| Risco | manutenção alta, diferença com a nota | o erro do fornecedor entra no livro | exige dono para as exceções |

C é a sugestão inicial para a maioria, como método, não como função pronta. Confirmar antes se o ERP e a versão permitem B e para quais tributos. **Aceitar o valor do XML não garante o crédito.** Não prometer quantas regras serão eliminadas.

## Regra criada que não calcula, em qualquer ERP
Verificar nesta ordem: filial (a regra existe ou é compartilhada com ela?); situação e vigência na data do documento; enquadramento (produto, operação, parceiro, UF); base, alíquota e CST/cClassTrib completos; mesmo teste na matriz e na filial. Não apontar causa única sem evidência. Os termos do ERP só entram depois que o usuário disser qual é.

## Perguntas ao fabricante ou à consultoria
1. Qual versão ou pacote trata IBS, CBS e IS na emissão e na entrada?
2. Na entrada, o valor do XML é gravado, recalculado ou comparado? Por item?
3. De onde vem o cClassTrib: produto, operação ou regra fiscal? Como a tabela oficial é atualizada?
4. Dá para reter a nota com divergência antes do lançamento? Quem libera?
5. Mudar a operação ou reprocessar recalcula os tributos?
6. Como os tributos atuais convivem com os novos, sem calcular em dobro?
7. Como a regra trata data de vigência e como se desfaz?

## Saída: o que conferir em qualquer ERP
Cadastro do produto e do cliente → operação → regra com CST e cClassTrib → cálculo por item → XML → livro, financeiro e contábil. O mesmo produto pode ter tratamentos diferentes conforme a operação.

## Testes mínimos em homologação
| Teste | Esperado |
|---|---|
| Nota coerente | livro igual ao XML, por item |
| Nota com um item errado e total que fecha | retida antes do lançamento |
| Itens com cClassTrib diferentes na mesma nota | cada item com o seu |
| Data antes e depois da mudança | regra certa em cada data |
| Item com diferimento | nenhum crédito indevido |
| Reprocessar e desfazer | resultado conhecido, sem duplicar |

## Resposta
Quem configura, quem confere, como testar e como desfazer. Se citar um ERP só como exemplo, dizer que é exemplo.

## Fontes de fabricantes (consulta em 25/12/2026; reabrir antes de afirmar)
**Senior ERP XT 5.10.4** (não vale para outro produto Senior)
- [Parametrização](https://documentacao.senior.com.br/gestaoempresarialerp/5.10.4/reforma-tributaria/parametrizacao-reforma-tributaria.htm): a Reforma só é atendida a partir da 5.10.4.62. Telas lidas em 25/12/2026: F070FEF (habilitar o cálculo por filial), F027SCR (cadastro do cClassTrib), F027LSF (ligação com CFOP/NCM/NBS), F001TCP (Recupera CBS e IBS nas compras).
- [Prorrogação](https://documentacao.senior.com.br/gestaoempresarialerp/5.10.4/reforma-tributaria/prorrogacao-reforma-tributaria.htm): datas alteradas à mão para 01/03/2027, em cada empresa e filial. O guia manda esperar a oficialização do adiamento; conferir vigencias.md. O processo automático 194 (fim do PIS/Cofins) não volta sozinho depois de executado. **Diferença a avisar** (relido em 31/12/2026): os ajustes C6 e C7 deixam as alíquotas de 2026 no destaque até 28/02/2027. A SEFAZ aceita as duas até essa data (NT v1.62), mas o comunicado RFB/CGIBS orienta destacar 10,4% e 0,1% já em 01/01/2027. Confirmar com a Senior antes de mudar a vigência das alíquotas; se o ERP recalcular, notas certas de janeiro e fevereiro podem sair como divergentes.
- [CPR-000INECN01](https://documentacao.senior.com.br/gestaoempresarialerp/5.10.4/identificadores_regras/cpr_000inecn01.htm): na entrada, recalcular ou assumir os valores do XML. Em devolução ou retorno com nota de saída vinculada, valem os valores da nota de origem.
- [CPR-000TORTC01](https://documentacao.senior.com.br/gestaoempresarialerp/5.10.4/identificadores_regras/cpr_000tortc01.htm): tolerância por item. Inativo, qualquer divergência bloqueia; o valor gravado é o do ERP. Não atua quando os valores do XML são assumidos.

**SAP ERP e S/4HANA** (prévia pública; solução exige login)
- [KBA 3642384](https://userapps.support.sap.com/sap/support/knowledge/en/3642384): guia da reforma, com ERP/ECC, S/4HANA e Private Edition. A Public Edition não consta na lista.
- [KBA 3711861](https://userapps.support.sap.com/sap/support/knowledge/en/3711861): erros quando o XML vem sem IBS/CBS e o pedido tem as condições.
