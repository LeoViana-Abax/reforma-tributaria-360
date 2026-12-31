# Ferramentas locais (não são motor fiscal nem validador de autorização)

Execute a partir da pasta da skill, em diretório de trabalho isolado com arquivos autorizados. Python 3.10+; dependências em scripts/requirements.txt (a inspeção e a conferência de XML usam só lxml). Não instalar dependências sem autorização do ambiente. Se indisponível, analisar com ferramenta XML segura equivalente e informar limitações. Nunca fazer upload de dados de clientes para sites externos, nunca executar XML, e nunca alterar originais. JSON/CSV resultantes podem conter valores comerciais: guardar de forma privada/anonimizar antes de compartilhar.


Conferir IBS/CBS de uma nota ou de um lote, com planilha: conferencia-xml.md. Painéis e pacote: ferramentas-pacote.md.
As saídas JSON podem ser grandes: ler contagens e filtrar o que interessa, sem carregar o arquivo inteiro.

## Inventário seguro XML e XSD
`python scripts/inspecionar_xml.py caso.xml --out /caminho/novo-inventario.json`

`python scripts/inspecionar_xml.py lote.zip --schema /pasta-oficial/entrada.xsd --schema-root /pasta-oficial --out /caminho/novo-inventario.json`

- Use somente pacote XSD oficial exato (inclusive dependências), mesma versão e envelope para todos arquivos da execução. Baixe/valide a origem separadamente; script não confirma que XSD é oficial. Registre hash do pacote e URL/versionamento, além do hash de entrada retornado.
- Limites: 500 documentos, 16 MiB por XML e 128 MiB no total, 10 mil campos candidatos por XML. ZIP não é extraído; rejeita caminhos perigosos; parser sem DTD, entidades externas e web. Validação XSD local com dependências delimitadas.
- Inventário retorna raiz/namespace/versões declaradas e valores numéricos candidatos com caminhos locais e namespaces, sem nomes de arquivos/identificadores textuais. Não é parser semântico completo: tags não listadas podem existir, números de campos candidatos podem ter outra semântica, infira só após documentação oficial. Hash identifica o arquivo sem expor chave. Verificar separadamente eventos/protocolo, modelo declarado, estado de autorização, assinatura, cálculo e regras de negócio. XSD_VALIDADO não significa nota autorizada.
- Para lotes com diferentes schemas, agrupar por modelo/versão e executar separadamente. Arquivos muito grandes ou XML inválido exigem investigação individual. Erros de compilação interrompem execução, não significam XML inválido. Não apresentar traceback com dados sensíveis.

## Conferência por CSV
Copie assets/entrada_conferencia.csv para um arquivo novo de entrada; delimite por ponto e vírgula. Use ponto decimal, percentuais numéricos (1 = 1%), sem separador de milhar. Uma linha por cenário/documento/item/tributo. Fonte ID para regra comprovada ou premissa ID para simulação (marcar claramente). Campos base e aliquota devem ser efetivos conforme regra. Só marcar formula_confirmada=sim após checar que base × percentual / 100 é fórmula apropriada; deixar em branco quando não aplicável. Informar casas e arredondamento (HALF_UP, HALF_EVEN, DOWN) verificados. Tolerância é opcional e só preenchida se fundamentada; sem tolerância comparação exata. valor_xml/valor_erp podem estar vazios e ficam pendentes, não zero.
`python scripts/conferir_calculos.py entrada.csv --out /caminho/novo-calculo.json`
A ferramenta usa Decimal, calcula valor antes/depois arredondamento e deltas observado menos esperado. Colunas opcionais: reducao_aliquota_percentual, redutor_compra_gov_percentual, diferimento_percentual, valor_devolucao e reducao_base; vazias significam não aplicável. Os percentuais são informados por quem usa: a ferramenta não descobre a redução, a base, o crédito nem a vigência. Não somar itens sem regra de totalização confirmada e sem agrupar cenário, documento e tributo. Conferir resultado antes de montar Excel; preservar precisão e fórmulas editáveis.

## Auditoria de saneamento (comparação determinística, não classificação fiscal)
Copiar assets/entrada_saneamento.csv e preencher CSV UTF-8 (delimitador ;). Uma observação por chave: empresa, filial, entidade (PRODUTO/SERVICO/FORNECEDOR/CLIENTE/REGRA), id pseudônimo (chave do SKU/parceiro já reconciliada), ponto (documento/item/controle ou identificador de contexto), papel_operacao (lado e cenário), competencia (YYYY-MM-DD), campo lógico. Origem XML, ERP ou REGRA (regra esperada comprovada para o mesmo contexto, não código deduzido); valor como texto sem remover zeros iniciais, evidência ID, aplicabilidade e semantica_confirmada = SIM/NAO/DESCONHECIDO. Manter campo NBM separado se não comprovada equivalência; nunca inferir relações automaticamente, casar por descrição ou alterar dado. A normalização prévia deve verificar unidades e chave, versão e data, mesmo papel; parceiro fora da XML não é faltante se não aplicável. Usar identificadores fictícios/pseudônimos no compartilhamento.
`python scripts/auditar_saneamento.py entrada.csv --out /caminho/novo-diagnostico.json`
Resultados: AMBIGUO (duplicata de origem), NAO_APLICAVEL, NAO_AVALIADO (semântica/aplicabilidade não confirmada), SEM_EVIDENCIA, SEM_DADO, SEM_COMPARADOR, COINCIDE_OBSERVADO, DIVERGENCIA_OBSERVADA. Comparação literal só entre fontes confirmadas de mesmo contexto. Igualdade não prova validade; divergência não escolhe quem está certo. Denominador = campos contextualizados, comparáveis separados dos demais; não é % de produtos nem % de conformidade. Agregar por entidade/status, use gráfico de contagem e trate campos não avaliados separadamente. Se não há extrato ERP, preparar layout e cobertura de XML, não inventar comparador. Sem alteração de entradas, saída nova privada; não enviar cadastros a serviços externos.

## Testes dos scripts
`python scripts/testar_ferramentas.py`, `testar_conferencia.py`, `testar_saneamento.py` e `testar_entrega_v3.py`. Usam dados sintéticos.
