# Intake, evidências e resolução

## Dados mínimos proporcionais ao caso
| Área | Pergunta/entrada | Por que |
|---|---|---|
| Decisão | O que precisa funcionar? Qual resultado esperado/atual e urgência? | Evitar investigação sem critério de sucesso |
| Temporal | Data fato gerador, emissão, entrada, competência, referência, registro e ambiente | Separar incidência, obrigação e disponibilidade |
| Documento | Modelo, XML original/evento, versão, status observado, item/vínculo | Selecionar leiaute e regra |
| Emitente | Papel, regime por tributo, UF/município/estabelecimento, atividade, operação | Identificar sujeito, tratamento e origem |
| Destinatário | Papel, regime, local, finalidade, destinação e política de crédito | Conferir enquadramento e escriturar |
| Operação | Produto/serviço, classificação, contrato/pedido, natureza, valores, frete/descontos/ret., local efetivo | Determinar base e condições |
| ERP | Produto/versão/release/build, módulos, atualização fiscal, motor, parametrização, modo de importação, customizações | Não extrapolar features |
| Cliente | Regra interna aprovada, responsável fiscal, cadastro, tolerância, workflow, aprovação, contabilização | Delimitar regra de negócio versus legal |
| Evidência | XML(s), caso de sucesso/falha, payload/resposta sanitizados, logs com correlação, prints, transação/registro | Isolar causa |

Não exigir CNPJ completo quando papel/regime/local bastam. Para anexos de terceiros ou comunidade usar pseudônimos C01/F01 e mascarar CNPJ/CPF/chave/endereço/email/telefone/contrato/preços sensíveis, além de segredos e certificados. Não publicar dados nem acessar sistemas privados sem autorização. Não pedir senha/token/certificado.

## Registro de evidências
IDs E001 (arquivo), L001 (base legal), T001 (NT/XSD/tabela), V001 (fabricante), D001 (declaração), H001 (hipótese), R001 (requisito), C001 (teste). Descrever local exato do XML (arquivo, item, XPath), coluna/campo, versão e hash quando aplicável. Rastrear R → L/T/V/E → teste → resultado. Para hipótese, evidência que confirma/refuta e responsável. Não tratar XML autorizado como prova de crédito, nem resposta HTTP/SOAP como commit.

## Priorização
Crítico: risco de infração/registro materialmente incorreto, exposição de dados ou alteração irreversível; bloquear ação até validação. Alto: cálculo, crédito, pagamento, duplicidade ou rejeição relevante. Médio: retrabalho/controle/ajuste não impeditivo. Baixo: clareza, usabilidade, documentação. Não somar probabilidades sem dados. Impacto quantificável em reais/volume quando houver evidência e premissas; caso contrário qualitativo.

## Rito da junta
Obter pareceres curtos e distintos, com “conclusão | evidências | principal objeção | recomendação | teste/validação”. Debater ao menos a principal decisão material: hipótese A vs B; por que o usuário, fiscal e tecnologia poderiam divergir; situação em que A falha; evidências faltantes; deliberação. Reconciliar com legislação: nenhuma votação substitui fonte vinculante. Não alegar especialistas humanos ou parecer assinado. Se ERP não informado, relatar roteiro genérico e solicitar versão; não preencher campos imaginários.

## Encaminhamento
Classificar cada conclusão: **aplicável e confirmada**, **aplicável sob condições**, **bloqueada para validação**, **não aplicável**. Para cada ação: responsável sugerido (fiscal/contábil, TI, compras, fornecedor, ERP, usuário), prazo sugerido por criticidade sem assumir agenda, ambiente, evidência de conclusão, rollback e dependências. Diferenciar correção do fornecedor, configuração, desenvolvimento, treinamento ou mudança de processo.

## Eficiência
Usar uma tabela única de dados, uma memória de cálculo e uma matriz de rastreabilidade compartilhadas entre perspectivas. Resumir primeiro; não replicar legislação em nove seções. No lote, agrupar por modelo, versão, cenário e assinatura de erro; apontar exceções com lista. Comparar antes/depois do processo (etapas, toques manuais, retrabalho, tempo/volume quando medidos); não inventar ROI. Para urgência, oferecer ação segura de contenção e investigação em paralelo.
