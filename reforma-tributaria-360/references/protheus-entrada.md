# Protheus: entrada por XML com IBS, CBS e IS
Basta este arquivo para dúvidas de entrada. Consulta ao TDN: 24/12/2026. Reabrir a página da fonte antes de afirmar release, campo ou data; se não abrir, informar a data desta consulta e o link. A documentação não prova o que está instalado no cliente. [Tn] indica a fonte. **PROPOSTA** é método desta skill, não função da TOTVS. **TESTAR** não é respondido pela documentação lida.

Lembretes: a regra só calcula com status "2 - Aprovada", e a configuração mínima é verificada por filial [T2]. No modelo híbrido, o Configurador tem prioridade sobre a TES [T1]. IDs TOTVS: IBS estadual 000060, CBS 000062 [T2]; o do IBS municipal não foi lido, conferir no TDN. Sem regra de escrituração, valem os dados da TES [T4]; o cClassTrib fica na escrituração e depende da tabela oficial importada (CKB) [T5]: ver seção 2 de protheus-configurador-tributos.md. A TES costuma controlar também estoque e financeiro; levantar antes de retirá-la.

## 1. Três formas de tratar o tributo do fornecedor
| | A. Recalcular | B. Aceitar os valores do XML | C. Aceitar e conferir (**PROPOSTA**) |
|---|---|---|---|
| Como funciona | ao informar o CFOP de entrada no monitor, o Configurador calcula conforme as regras [T6] | operandos de integração recebem base, alíquota e valor sem recalcular [T7][T8] | caminho B, mais conferência independente antes de classificar |
| Regras a manter | todas as combinações de base e alíquota da entrada | base e alíquota genéricas; escrituração e perfis continuam | iguais a B, mais a lista de exceções |
| Tributos no Importador XML | os que tiverem regra | **somente IBS, CBS e IS** [T8] | IBS, CBS e IS |
| Risco principal | manutenção alta e divergência com a nota | o erro do fornecedor entra no livro | exige rotina de exceção com dono |
| Indicado para | operações críticas ou conferência total | fornecedores estáveis, tratamento simples | padrão sugerido para a maioria |

## 2. Por que B reduz regras
O fornecedor já determinou base e alíquota de cada item. Em vez de reproduzir cada combinação, a empresa recebe os números. Reduz regra de **base e alíquota**. Não elimina escrituração, CFOP de entrada, perfis, financeiro nem análise de crédito.
Não prometer percentual de redução: contar as regras do cliente antes e depois.

## 3. Passo a passo do caminho B [T7][T8]
1. Confirmar o pacote: a documentação aponta a expedição contínua de dezembro/2025 para fontes e dicionário.
2. Importar o XML. O Importador grava IBS, CBS e IS na tabela **DKM** e exibe na aba "Impostos" do monitor (COMXCOL).
3. Regra de base: valor de origem "11 - Fórmula Manual", fórmula `O:BASE_INTEGRACAO`.
4. Regra de alíquota: valor de origem Fórmula Manual, fórmula `O:ALIQUOTA_INTEGRACAO`. (A página de operandos mostra o código 11; a de boas práticas lista Fórmula Manual como 06. Seguir o que a tela exibir.)
5. Regra de escrituração: incidência **"8 - Integração"**, com todos os campos preenchidos. É obrigatória neste caminho.
6. Regra de cálculo: vincular as anteriores, limpar a fórmula e usar `O:VALOR_INTEGRACAO`. Completar os perfis.
7. Informar o CFOP de entrada e gerar pré-nota ou documento classificado.

## 4. Limites documentados
- Os operandos devem ser usados sozinhos; não podem compor outro cálculo. [T7]
- Exigem tributo com ID TOTVS. [T7]
- No Importador XML, o processo não vale para ICMS, IPI, PIS, COFINS ou ISS. [T8]
- No reprocessamento, a incidência 8 regrava os valores recebidos: não corrige valor errado. [T7]

## 5. Pontos a TESTAR em homologação antes de recomendar
- Se uma única escrituração atende vários cClassTrib, ou se é preciso uma por tratamento. É o que define a redução real de regras.
- Redução, diferimento, tributação regular e crédito presumido.
- CFOP alterado na classificação da pré-nota: os impostos são mantidos ou recalculados?
- Alíquota com mais de duas casas: DKM_XMLALQ e DKM_ALIQ têm duas decimais. [T8]
- Devolução, nota de crédito/débito, CT-e e NFS-e.
- Efeito em custo, contabilização, título a pagar e apuração.

## 6. Conferência do caminho C (PROPOSTA)
A DKM guarda o valor do XML (DKM_XMLBAS, DKM_XMLALQ, DKM_XMLVLR) separado do valor informado (DKM_BASE, DKM_ALIQ, DKM_VALOR). [T8] Isso permite trilha de auditoria. Somente leitura; nunca gravar direto na tabela.

| Verificação | Se falhar |
|---|---|
| base × alíquota efetiva fecha com o valor, por item | falar com o fornecedor |
| soma dos itens fecha com o total do XML | bloquear classificação |
| par CST/cClassTrib existe na tabela vigente na data | escalar ao fiscal |
| cClassTrib coerente com o histórico do item e do fornecedor | revisar |
| valor informado diferente do valor do XML | exigir justificativa e aprovador |
| destinação da compra permite crédito | **não apropriar** até a decisão fiscal |

**Aceitar o valor do XML não é aceitar o direito ao crédito.** O XML prova o que foi destacado. O crédito depende de regime, destinação e condições legais de quem compra. Item com diferimento, isenção ou alíquota zero, em regra, não gera crédito (LC 214/2025, art. 49).

## 7. Como escolher
1. O tributo é ICMS, IPI, PIS, COFINS ou ISS? → caminho A.
2. É IBS, CBS ou IS e o pacote está instalado? Se não → caminho A até atualizar.
3. Há regime especial, operação incomum ou fornecedor com histórico de erro? → caminho A ou C com bloqueio.
4. Demais casos → caminho C.

## 8. Roteiro por operação
Ponto de partida. CFOP, CST e cClassTrib dependem do caso e não são indicados aqui.

| Operação | Caminho inicial | Perfis e regra | Conferir antes de escriturar |
|---|---|---|---|
| Compra para revenda | C | produto por tratamento; participante por regime do fornecedor | cClassTrib do fornecedor contra o tratamento esperado do item |
| Insumo ou matéria-prima | C | separar da revenda pelo CFOP de entrada | destinação real e, se houver, diferimento ou suspensão |
| Uso e consumo | C, com escrituração própria | não reaproveitar a escrituração de insumo | se há crédito: LC 214/2025, arts. 47 e 57 |
| Ativo imobilizado | A ou C | escrituração e integração com o ativo próprias | crédito, custo do bem e controle patrimonial |
| Serviço tomado | A até testar NFS-e | código de serviço em vez de NCM | local da operação, retenções e município |
| Frete (CT-e) | A até testar CT-e | regra própria de transporte | tomador e vínculo com a nota da mercadoria |
| Fornecedor do Simples | A ou C | perfil de participante separado | regime de IBS/CBS do fornecedor e crédito permitido |
| Devolução de venda | A | seguir a nota de origem | tratamento e alíquota da data da operação original |
| Importação | A ou operandos via SIGAEIC [T7] | regra específica | base, declaração e tributos na data |

## 9. Resposta esperada
**Dizer sempre, com clareza:** (1) no Importador XML, vale só para IBS, CBS e IS; (2) a escrituração continua obrigatória; (3) aceitar o valor do XML não garante o crédito; (4) a redução de regras depende de teste, sem adjetivo como "bastante".

**Modo Rápido:** recomendar um caminho, dizer o limite principal e dar até cinco passos, agrupando telas no mesmo passo. Responder antes de perguntar. Oferecer o roteiro completo em vez de despejá-lo.

**Modo ERP completo ou Parecer:** caminho escolhido por grupo de operação e motivo; regras antes e depois, somente se contadas no ambiente; roteiro de telas; testes com resultado esperado; reversão; quem aprova.

Dados que mudam a resposta (pedir no máximo três): release e pacote; Importador XML, TOTVS Transmite ou solução de terceiro; quantidade de regras e filiais; operações e regimes envolvidos.

Se a entrada usar solução de terceiro, os passos do Importador não se aplicam automaticamente; verificar o contrato da integração.

## Fontes (TDN TOTVS)
- [T1] Modelo Híbrido × Configurador: https://tdn.totvs.com/pages/viewpage.action?pageId=1161106151
- [T2] Central de Diagnóstico, Configurações Mínimas: https://tdn.totvs.com/pages/viewpage.action?pageId=1027814147
- [T4] Boas Práticas, Regras de Cálculo: https://tdn.totvs.com/pages/viewpage.action?pageId=887731155
- [T5] Adequação aos códigos cClassTrib: https://tdn.totvs.com/pages/viewpage.action?pageId=962623217
- [T6] IX14, Importador XML x Configurador: https://tdn.totvs.com/display/PROT/IX14+-+Importador+XML+x+Configurador+de+Tributos
- [T7] Operandos de Integração: https://tdn.totvs.com/pages/viewpage.action?pageId=932351237
- [T8] IX19, Importação de notas com CBS/IBS/IS: https://tdn.totvs.com/pages/viewpage.action?pageId=1005892856
