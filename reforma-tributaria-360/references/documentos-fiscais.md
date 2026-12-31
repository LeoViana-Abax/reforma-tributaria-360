# DF-e, XML, eventos e homologação

## Roteamento por família
| Família | Verificar primeiro |
|---|---|
| NF-e, NFC-e | modelo, namespace, MOC, NT RTC, envelope/documento/evento, schema e regras por item/total |
| CT-e, CT-e OS | versão, documento de transporte, tomador, prestação, componentes, subcontratação/redespacho, eventos e ajustes |
| NFS-e | padrão nacional ou municipal, DPS versus NFS-e processada, identificadores, serviço/local, retenções, ADN e API/versão |
| MDF-e | documento logístico, vínculos/eventos; não inferir incidência a partir de manifesto |
| BP-e, NF3e, NFCom | portais oficiais e regimes setoriais; validar qual grupo RTC existe e vigência |
| DC-e, NFAg, NFGás, NF-e ABI e outros | verificar existência oficial, modelo, maturidade, HML/PRD, escopo, disponibilização e versão; sem inventar código ou schema |
| Débito/crédito/devolução/complemento | tipo/finalidade/evento de ajuste no modelo específico; verificar motivo, referência e granularidade; nunca assumir mapeamento universal |

## Pipeline
1. Inventariar arquivos, distinguir XML fiscal, evento, resposta, protocolo, distribuição/compactação, template, arquivo estranho; preservar original, hash e nome. Descompactar com limite de tamanho/quantidade e sem caminhos perigosos.
2. Inspecionar de modo seguro (DTD/XXE/entity expansion desativados, sem resolução de rede, sem executar macros). Não publicar chaves, endpoints privados, CPFs/CNPJs, nomes, segredos. Para lote, usar script local e revisar resultados.
3. Identificar namespace, raiz, envelope, versão e eventual modelo interno; não confundir versão de envelope com versão de leiaute. Extrair item, hierarquia, ocorrência e XPath completo. Conferir datas/status/protocolo; autorização só se evidência confiável, assinatura não é validada apenas por XSD.
4. Baixar XSD **oficial** do pacote correspondente, preservar dependências, versão/hash e fonte; selecionar XSD de entrada que corresponde ao envelope. Rodar validação offline. Se indisponível, declarar “XSD NÃO VALIDADO” e listar campos verificados manualmente. Validar regras de negócio publicadas separadamente; XSD aprovado não prova conformidade fiscal, integridade de assinatura nem autorização.
5. Conferir grupos tributários campo a campo conforme documentação da versão. Extrair valores, bases, percentuais, classificações, referências, quantidades, componentes e totalizadores, item e total; não somar campos aninhados duas vezes. Representar ausente, vazio e zero separadamente. Mapear XPath → semântica → regra → destino ERP → tipo/tamanho/precisão → obrigatório condicional → origem do valor → validação.
6. Comparar XML, documento de origem, regra legal, ERP e pagamento. Para cada divergência apontar arquivo/item/campo/valor, esperado, fonte/versão, severidade, causa provável, teste e recomendação.
7. Para documento real que precisa correção, recomendar procedimento fiscal permitido (evento/cancelamento/substituição/emissão de ajuste etc., conforme modelo e fatos); preservar XML autorizado integralmente, jamais editar nem simular assinatura/protocolo válido.

## XML fictício e mutações para testes
- Gerar do zero com leiaute oficial aplicável ou derivar cópia de teste anonimizando todas as partes e referências. Não deixar chave/protocolo/assinatura de produção; não afirmar autorização nem emitir/transmitir. Nomear TESTE_NAO_AUTORIZADO; não inserir tags desconhecidas no XML validável para etiquetá-lo; usar nome/README externo e somente campos de ambiente válidos conforme schema.
- Se necessário usar valores sintéticos plausíveis e critérios de formato publicados. Nunca reaproveitar identidade real para simular autorização. Distinguir teste positivo de rejeição intencional; não fabricar retorno de governo.
- Produzir manifest.json/csv: caso, objetivo, data, modelo/versão, ambiente, fonte XSD/regra, arquivo/hashes, premissas, alteração antes/depois, esperado no parser/XSD/negócio/ERP, testes executados e resultado de cada camada. Incluir arquivos negativos quando pedidos (ex.: campo ausente, código incompatível, total inconsistente, duplicidade, versão).
- Validar antes e depois, comparar árvore/campos e recomputar valores sob a fórmula documentada. Usar valores distintos para testar mapeamento; não alterar tributo ou total sem recalcular dependências. Marcar como não validado quando pacote XSD completo não disponível.
- Não usar schema de NF-e para NFS-e. Campos de nova NT podem coexistir com legado; não remover PIS/COFINS/ICMS/etc. com base apenas na existência de IBS/CBS.
