# Integração, causa raiz, especificação, homologação

## Árvore de investigação (evidência antes de hipótese)
| Camada | Sintoma provável | Teste discriminante |
|---|---|---|
| Emissão/DF-e | classificação/tributo ou versão incoerente | fonte oficial, XSD e regra por item; comparar XML original e autorização |
| Captura | XML não chegou, duplicado, evento errado | identificador/hash, origem, registro de recebimento, reprocessamento controlado |
| Parser/mapping | tags omitidas, namespace/versão, valores decimais | extrair XPath; comparar mensagem normalizada antes/depois; presença/zero |
| Cadastro/pedido | natureza, unidade, classificação, regime, preço incompatíveis | compare pedido/cadastro e documento, valide vigência e chaves |
| Motor fiscal | regra não encontrada/base divergente | detalhe de cálculo com regra vigente, cenário de controle e versão ERP |
| API/processo | retorno sucesso sem registro ou erro genérico | correlação, request/response, log, transação e consulta do documento persistido |
| Escriturador | bloqueio, tabela manual, lançamento incorreto | passos reais, validação UI/relatório, exceções, autorização fiscal |
| Financeiro/contábil | valores diferentes/contas incorretas | reconciliação por item e total, contas, pagamento, apuração |

Criar uma tabela Hipótese → evidência a favor → evidência contra → teste de baixo custo → resultado → estado. Variar uma variável por teste; comparar caso “OK” e “falha” equivalente. Documentar causas confirmadas, não só suspeitas. Erro fiscal pode exigir correção na origem; regra interna não deve mascará-lo.

## Contrato funcional/técnico
- Escopo/invariantes, atores, AS-IS/TO-BE, gatilho, passos, caminho feliz, falhas/compensação e alertas.
- Modelar representação intermediária versionada por DF-e: ids internos, modelo, data, partes/estabelecimento, itens, grupos de tributos, presença/ausência, base/aliquota/valor, classificação e referência, moeda, totais; não renomear campos sem semântica. Preservar XML original e hash.
- Mapa por linha: requisito R-ID, modelo/versão/XPath, sentido, tipo/precisão/cardinalidade, obrigatoriedade condicional, semântica + fonte, transformação (inclusive arredondamento), dados de origem, ERP/módulo/versão/campo confirmado, nulo/zero, default permitido, falha, teste.
- Definir política de determinismo: quem calcula, quem recebe, quando valida, qual evidência decide divergência. Não “recalcular e sobrescrever” XML fiscal. Comparar e encaminhar exceções aprovadas.
- Integração: autenticação sem embutir segredo, minimização, correlação, versionamento, compatibilidade, timeout, retry limitado só quando idempotente, deduplicação/replay, consulta de persistência, rollback, observabilidade e trilha de auditoria. Diferenciar sucesso transporte, sucesso aplicação, commit e validação fiscal.
- Segurança/implantação: HML primeiro, backup e plano de retorno conforme ERP, validação formal do fiscal, trilha e segregação de funções; não promover PRD por decisão de skill.

## Teste estruturado
| ID | Insumos/condição | Resultado esperado |
|---|---|---|
| CT01 | cenário tributário normal com fórmula confirmada | XML/cálculo/ERP conciliam |
| CT02 | data imediatamente antes/depois da mudança verificada | regra correta por data; não misturar ambientes |
| CT03 | regime/origem/destino/finalidade alterado isoladamente | tratamento/controles específicos |
| CT04 | redução/diferimento/ret./crédito conforme hipótese legal | cálculo e escrituração conforme evidência |
| CT05 | grupo ausente, zero ou inválido | comportamento distinto conforme schema/regra; mensagem acionável |
| CT06 | vários itens, arredondamento, quantidades/total | valores conciliados sem duplicação |
| CT07 | débito/crédito/devolução e referência inválida | exceção ou ajuste conforme norma |
| CT08 | lote com versão diferente, legado e RTC | parser seleciona versão; evita perda de tributos |
| CT09 | timeout/retry/duplicidade | sem duplo registro, estado consistente e rastreável |
| CT10 | retorno OK mas sem registro ou rollback | correlação e detecção de falha/pendência |
| CT11 | OC divergente ou preço/total diferente | workflow autorizado de exceção, sem mascarar divergência |
| CT12 | reconciliação contábil/financeira | documentos, base, tributos, estoque, contas e pagamento concordam |

Selecionar testes pertinentes e expandir por release/modelo. Para cada caso preencher pré-condição, entradas sintéticas, passos, resultado esperado mensurável com fontes, resultado obtido (se executado), ambiente, responsável, evidência e status: não executado/aprovado/reprovado/bloqueado. Não afirmar homologação se apenas especificou testes. Tolerância derivada de regras oficiais ou política aprovada e identificada; nunca tolerar erro fiscal proibido.
