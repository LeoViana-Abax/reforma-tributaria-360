# Análise tributária por operação: roteiro, não tabela de alíquotas

## Eixos de decisão
- Data de referência; regime de transição e coexistência de tributos por competência e evento; confirmar atos excepcionais e data de exigibilidade.
- Natureza econômica real, papel do estabelecimento, sujeito passivo, destino/local da operação/prestação/consumo, contraprestação, regime das duas partes.
- Classificação: NCM/NBS/lista de serviço, CFOP/natureza, CST aplicável por tributo, cClassTrib e tabelas vigentes; não inferir classe apenas pela NCM ou por descrição livre. Verificar compatibilidade e condições legais.
- Incidência, não incidência, imunidade, isenção, suspensão, redução, diferimento, regimes específicos/diferenciados, monofasia, ZFM/ALC, cesta, condições e restrições; não generalizar.
- Crédito: elegibilidade, momento, extinção/condições, utilização, estorno, vedação, crédito presumido, documentação e papel do adquirente. Não equiparar destaque a crédito automático.
- Legados (ICMS/ST/FCP, IPI, PIS/COFINS, ISS e outros quando incidentes), retenções IRRF/INSS/CSLL etc. Não eliminar automaticamente um tributo pois novos campos foram preenchidos. Analisar IS por operação e bem/serviço quando pertinente.
- Pagamento e apuração: separar destaque, exigibilidade, débito, crédito, recolhimento, split payment, financeiro, apuração assistida/obrigações acessórias; conferir mecanismo efetivamente previsto e operacional.

## Cenários para triagem
| Operação | Pontos que exigem evidência |
|---|---|
| Entrada de mercadoria | finalidade revenda/insumo/consumo/ativo, estabelecimento, pedido, tributos destacados, tratamento do adquirente |
| Saída | local de destino, classificação, precificação, desconto/frete, consumidor ou contribuinte, cálculo e emissão |
| Serviço tomado/prestado | jurisdição/local de prestação/consumo, natureza do serviço, retenções, municipal/nacional, DPS/NFS-e e vínculos |
| Transferência, remessa, retorno, consignação | fato gerador e titularidade, remessa/retorno vinculados, regras particulares, impacto em estoque e apuração |
| Devolução, complemento, ajuste, débito/crédito | motivo, finalidade/tipo oficial, referência à nota original/item quando aplicável, datas, sinais, base e estornos |
| Importação | importador, definição de valor aduaneiro/base, local, documentação e tributos/regimes; validar regras inclusive serviços e intangíveis |
| Exportação | destinatário, consumo/destino, evidências e condições de desoneração/quais créditos subsistem |
| Transporte, energia, comunicação, água, gás | documento/regime setorial, incidência e local, regras de rateio e eventos; validar fonte específica |
| Simples/MEI | regime e opção pertinente ao IBS/CBS no período, requisitos, efeitos no crédito de terceiros; não presumir tratamento |
| Operações especiais | uso/consumo pessoal, brindes, doações, permutas, adiantamentos, descontos condicionais, plataformas, relações interdependentes; investigar caso a caso |

## Memória de cálculo
Por documento/item/tributo: fatos, base bruta, inclusões/exclusões com fonte, base tributável, alíquota nominal/efetiva (percentual com unidade), regra especial, valor calculado, valor XML, valor ERP, diferença, crédito elegível/não confirmado, arredondamento e referência. O mesmo campo pode ter significado diferente por leiaute. A base e a fórmula não são universais; comprovar antes de aplicar. Não somar retenções/tributos indiscriminadamente ao total; fazer ponte com os componentes e sinal previsto no leiaute e na operação. Comparar cenários em colunas distintas e marcar cada premissa de simulação.
Usar Decimal ou cálculo exato. Quando fórmula simples base × percentual for explicitamente correta, usar o script de conferência parametrizado. Para redução, cálculo por dentro/fora, diferimento, devolução ou crédito, derivar fórmula verificada e validar exemplos independentes. Não utilizar script genérico como motor fiscal.
