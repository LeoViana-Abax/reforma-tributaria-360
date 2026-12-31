# SAP: diagnóstico funcional e técnico
Método comum a qualquer ERP e artigos da SAP sobre a reforma: [erp.md](erp.md).

Confirmar edição, release, support package/feature pack, localização Brasil, deployment e componentes. ECC, S/4HANA on-prem/private/public e Business One são ambientes distintos; funções, tabelas e APIs não são intercambiáveis. SAP Help e SAP Notes oficiais aplicáveis, documentação do integrador e evidência do cliente.

## ECC / S/4HANA
1. Identificar processo MM (compras/recebimento/invoice verification), FI (contabilidade/financeiro), SD (venda/faturamento), localização Brasil, solução fiscal/DF-e e integração. Identificar company code, planta/estabelecimento, fornecedor/BP, material/serviço e pedido.
2. Rastrear pedido, entrada física/serviço, verificação da fatura (ex.: MIRO onde aplicável e confirmado), documento fiscal, lançamento contábil, contas e pagamento. Se apenas lançamento FI ou fluxo diferente, não forçar MIRO. Considerar 2/3-way match, tolerância de preço/quantidade, condição de pedido e diferença fiscal.
3. Confirmar motor/procedimento de cálculo, tax code, condições, determinantes Brasil, dados mestre, classificação, unidade, local da operação, datas de condição, contas contábeis, integração de documento fiscal e reporte. Separar imposto no pricing, no documento fiscal, na contabilização e apuração. Validar regra RTC no release e notas/pré-requisitos; não copiar transações/códigos universais.
4. Verificar se extensão do cliente recebe tributos de XML, determina no SAP ou reconcilia ambos; distinguir bruto/líquido da compra e valor a contabilizar/pagar. Averiguar divergência de preço/condição do pedido vs XML, imposto recuperável vs custo e validação por item. Não assumir que alteração de preço líquido pode ser resolvida por integração.
5. APIs/BAPIs/IDocs/OData/serviços e EXTENSÕES Z somente conforme contrato/versão do cliente; pesquisar documentação oficial (incluindo restrições S/4HANA Cloud Public). Não inventar BAPI, campo/condição, tabela, SAP Note ou transação; confirmar via documentação e configuração.
6. Validar documento registrado, histórico do pedido, item/tributo, FI/contas, logística e contabilização; detectar documento estacionado, falha de commit ou workflow e duplicidade; não realizar alterações sem aprovação.

## Business One
1. Confirmar versão, FP/PL, localização Brasil, HANA ou SQL Server, addons fiscais e interface (Service Layer / DI API quando suportadas na edição). Não usar conhecimento ECC/S4 como se fosse B1.
2. Rastrear cadastro parceiro, item/serviço, warehouse, pedido de compra, recebimento, nota de entrada, devolução/ajuste, determinação de impostos, códigos fiscais, contas e pagamento/apuração. Identificar regra de uso, NCM, CFOP e local conforme documentação do release.
3. Verificar o que é padrão B1 e o que é addon/localização/integração do cliente. Obter objetos/campos/metadados oficiais da API e versionamento; separar campos de usuário e customizações, sem inventar nomes.
4. Investigar diferenças XML ↔ parâmetros do B1 ↔ resultado de cálculo ↔ lançamento. Conferir persistência e referências a documentos-base, impostos, contabilidade e estoque/financeiro. Testar HML e rollback com procedimento suportado.

## Matriz de implementação
Registrar processo/transação confirmada, módulo, pré-requisito/release, regra fiscal (ID), origem do dado, condição/campo destino verificado, se mantém/recalcula/valida, regra de exceção, reconciliação, evidência do teste e responsável. Para acesso SAP for Me restrito, solicitar ao administrador exportar a nota aplicável. Se edição desconhecida, indicar caminhos condicionais, não fornecer receita operacional supostamente universal.

## Trilhas independentes 2.0
- **ECC:** material (NCM/NBM conforme configuração), cadastro fornecedor e cliente, organização/planta, pedido MM/SD, pricing/condições e código tributário, documento fiscal, MIRO/FI quando aplicáveis; confirmar release/nota e se cálculo externo/internalizado, divergência OC×XML, crédito/custo e contabilização. Referência ECC em fontes-oficiais.md não comprova procedimento do cliente.
- **S/4HANA:** edição/release, Business Partner e material, NCM, situação tributária de compras e vendas, integração DF-e, FI/contas, procedimento de pricing, tributo estatístico/não estatístico conforme vigência e edição. SAP Help de compras e vendas documenta mapeamento de tax situation em edições específicas (links em fontes-oficiais.md). Validar disponibilidade do release e distinguir cloud public das demais. Não copiar ECC.
- **B1:** parceiro e item, NCM e código imposto/determinação por utilização (produto ou serviço), documentos-base, compras e vendas, localização e addons, tecnologia HANA/SQL e API; confrontar nota, cobrança e lançamentos. Documentação da localização em fontes-oficiais.md não confirma disponibilidade RTC. Solicitar release FP/PL e nota aplicável; não utilizar MIRO, BAPIs ECC ou campos universais.
Para cada selecionado, mostrar “onde consultar dados mestres, de onde vem cClassTrib, onde a nota é emitida/recebida, onde confirmar valor no financeiro, quem resolve divergência e evidência de aprovação”. Se não houver documentação específica, fornecer nível lógico, indicar campo/rotina como a confirmar.
