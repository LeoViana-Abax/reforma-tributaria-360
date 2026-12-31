# Protheus: conceitos do Configurador de Tributos (FISA170)
Ler para TES x Configurador, anatomia da regra e regra que não calcula. **Entrada por XML:** ir direto a protheus-entrada.md. **Saída:** somar protheus-saida.md. Consulta ao TDN: 24/12/2026. Reabrir a página da fonte antes de afirmar release, campo ou data. A documentação não prova o que está instalado no cliente. [Tn] indica a fonte.

## 1. Conceitos que evitam erro
- **Dois motores.** No modelo híbrido, a TES segue calculando o legado compatível e o Configurador calcula os novos tributos. As regras do Configurador têm prioridade sobre o motor legado. [T1]
- **Prazo do híbrido.** A TOTVS prevê a convivência até dezembro de 2028, enquanto as regras da TES forem compatíveis com a lei. [T1]
- **Quando o ICMS sai da TES.** Se a memória de cálculo mudar, por exemplo com IBS e CBS na base do ICMS, a nova regra deve ficar no Configurador. Se a base atual muda ou não é questão jurídica por UF e operação: consultar a legislação e as orientações da UF. [T1]
- **A TES faz mais que imposto.** Ela também costuma definir movimento de estoque e geração de financeiro (conhecimento geral do produto, sem página consultada). Antes de falar em "abandonar a TES", levantar o que ela controla no ambiente.
- **Migrar um tributo não obriga a migrar todos.** A regra migrada precisa cobrir cálculo, escrituração, custo, contabilização e financeiro. [T1]
- **Status.** Regra "1 - Em teste" é ignorada pelo cálculo; precisa estar "2 - Aprovada". [T2]
- **Filial.** O diagnóstico de configurações mínimas é por filial: ter a regra na matriz não prova que a filial está configurada. [T2] Se a filial enxerga a regra da matriz depende do compartilhamento das tabelas do Configurador, como a F2B, no ambiente (lido só em resultado de busca, em 25/12/2026; TESTAR). Definir com o administrador; não mudar compartilhamento em base com dados sem orientação da TOTVS.

## 2. Anatomia da regra
| Camada | O que define | Atenção |
|---|---|---|
| Perfis | produto, operação (CFOP e tipo de operação), participante, origem/destino (UF) | são eles que enquadram a regra no documento [T3] |
| Base de cálculo | valor de origem, adições, deduções, reduções | uma base pode servir a várias regras [T4] |
| Alíquota | valor informado, URF ou fórmula | uma regra por alíquota, ou índice por NCM/serviço [T4] |
| Escrituração | cClassTrib/CST (CJ2), livro, efeito no total | sem ela, valem dados da TES [T4]; nela fica o cClassTrib [T5] |
| Regra de cálculo | junta tributo, vigência, base, alíquota, escrituração e perfis | IDs monitorados: IBS estadual 000060, CBS 000062 [T2] |

Tabela oficial cClassTrib: converter para CSV e importar em Cadastros > Tabela cClassTrib - IBS/CBS (grava na CKB). O arquivo precisa das colunas CST-IBS/CBS, Descrição CST-IBS/CBS, cClassTrib e Descrição cClassTrib. [T5]

## 3. Regra que não calcula: ordem de verificação (**PROPOSTA** desta skill)
1. Central de Diagnóstico na própria filial. [T2]
2. Status "2 - Aprovada" [T2]; vigência na data do documento.
3. Perfis contra o documento: produto, CFOP e tipo de operação, participante, UF. [T3]
4. Base, alíquota e escrituração vinculadas; cClassTrib/CST na escrituração. [T4][T5]
5. Reemitir ou reclassificar em homologação e comparar por item. Não apontar causa única sem evidência.

## Fontes (TDN TOTVS)
- [T1] Modelo Híbrido × Configurador: https://tdn.totvs.com/pages/viewpage.action?pageId=1161106151
- [T2] Central de Diagnóstico, Configurações Mínimas: https://tdn.totvs.com/pages/viewpage.action?pageId=1027814147
- [T3] Boas Práticas, Perfis: https://tdn.totvs.com/pages/viewpage.action?pageId=825324831
- [T4] Boas Práticas, Regras de Cálculo: https://tdn.totvs.com/pages/viewpage.action?pageId=887731155
- [T5] Adequação aos códigos cClassTrib: https://tdn.totvs.com/pages/viewpage.action?pageId=962623217
