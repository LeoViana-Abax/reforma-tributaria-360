# Conferir IBS e CBS de NF-e e NFC-e
`python scripts/conferir_xml_rtc.py nota.xml --out /caminho/conferencia.json` (aceita XML, ZIP ou pasta; até 5.000 arquivos; Python 3.10+ com lxml)

**Ler só o resumo da tela.** Ele traz contagem, problemas iguais agrupados, diferença somada, indício de causa, exemplos, alíquota diferente da geral, data futura, ambiente, protocolo e chave. Não abrir o XML inteiro nem o JSON de detalhe; se precisar de um item, buscar só aquele trecho. Se o resumo avisar que omitiu grupos, repetir com `--grupos` maior e outro `--out`. E0001, E0002... seguem a ordem dos arquivos informados.

## Lote com planilha
Acrescentar `--xlsx /caminho/lote.xlsx` (exige openpyxl). Serve para qualquer ERP. Abas:
- **Resumo:** quantos reter, valores a maior e a menor, problemas mais frequentes e andamento.
- **Notas:** decisão sugerida e motivo. RETER, VERIFICAR, SEM DIVERGÊNCIA ou IGNORAR (repetido ou evento). Acusa emissão futura, homologação, protocolo que não é de autorização e chave com dígito inválido.
- **Pendencias:** uma por linha, com valor na nota, esperado, indício de causa, o que fazer, quem começa e andamento.
- **Fornecedores:** ordem para Compras. **Aliquotas:** as que vieram nas notas, por mês.

**Alíquota:** a conta usa a da própria nota. Se ela difere da geral na data (2026 e 2027), a nota vira VERIFICAR, com efeito aproximado; não é erro certo, porque regime específico pode ter outra. Citar essas notas na resposta: podem ser a maior diferença do lote e não entram nas somas. Em compra governamental a partir de 01/03/2027, a comparação usa a distribuição por ente (vigencias.md). De 01/01 a 28/02/2027 a SEFAZ aceita também o conjunto de 2026: a ferramenta não acusa, mas a aba Aliquotas mostra; o comunicado orienta destacar a de 2027 (vigencias.md). Fora de 2026 e 2027, comparar com vigencias.md.
**Problema achado fora da ferramenta:** em uma cópia da planilha, acrescentar a linha no fim da aba Pendencias com ID da nota, Problema, O que fazer e Andamento "a tratar". Só vira mensagem se o Fiscal preencher a orientação e liberar.

Na resposta: quantas notas reter, os dois ou três problemas principais, quem age primeiro e o link da planilha. Listar notas no chat só se o usuário perguntar quais são ou se forem até dez; acima disso, apontar a aba Notas. "Com quem falo primeiro" é o Fiscal; a aba Fornecedores dá a ordem de Compras depois dele. A tela já traz as notas a reter e os fornecedores principais; não é preciso reler a planilha. Dizer que SEM DIVERGÊNCIA não é autorização para lançar nem prova de crédito, e que a diferença não é valor a recuperar. Compras só procura o fornecedor depois do Fiscal. Cancelamento só aparece se o XML do evento estiver no lote; sem o retorno da SEFAZ no arquivo, sai como "sem comprovante de registro". A planilha e o JSON têm fornecedor, CNPJ e chave: não enviar a sites externos.

## Mensagem ao fornecedor
`python scripts/mensagem_fornecedor.py lote.xlsx --pasta /caminho/mensagens` gera um texto por CNPJ, com nota, chave, item, valor informado e valor esperado; acima de 20 pontos, com planilha anexa.
- **Liberação:** só entram linhas da aba Pendencias com Andamento "com Compras", que é o aval do Fiscal. Quem muda é a empresa, na planilha salva; não mudar pelo usuário nem supor o aval. "Orientação do Fiscal ao fornecedor" vai no texto; "Observação" é interna.
- **Sem aval:** explicar o passo e oferecer `--previa`, que gera RASCUNHO para o Fiscal revisar; cancelamento, protocolo e chave ficam fora, porque o Fiscal consulta a SEFAZ antes. Pedido direto de mensagem, sem aval dito: gerar a prévia.
- **Uma nota só, no chat:** escrever a mensagem com a mesma estrutura. Pedir verificação, não acusar; não ameaçar, não falar em crédito nem impor carta de correção, cancelamento ou nota complementar: a forma de corrigir é definida pelo Fiscal e pelo emitente.
- Na resposta: o que saiu, o que ficou sem liberação (a tela lista) e a pasta; texto no chat só se for uma mensagem ou se pedirem. Se o mesmo fornecedor ainda tiver nota sem liberação, avisar que pode haver segunda mensagem. Se quem pede for o próprio responsável fiscal, basta ele mudar o Andamento.
- A skill não envia. Conferir destinatário, preencher [data], [nome] e [empresa], e depois mudar o Andamento para "com o fornecedor". Planilha feita antes da 3.6 também funciona, sem a coluna de orientação.

## O que é conferido
- **Confere:** alíquota efetiva, diferimento, IBS e CBS por item, e totais de IBS/CBS, pela NT 2025.002-RTC v1.62, com tolerância de 0,01 por item.
- **Situações:** ARITMETICA_OK, ALERTA, DIVERGENTE, AUSENTE, NAO_COBERTO, SEM_VALORES, SEM_GRUPO_IBSCBS, ERRO_ESTRUTURA, ERRO_LEITURA, MODELO_NAO_SUPORTADO, DUPLICADO, EVENTO.
- **NAO_COBERTO:** monofásico, ZFM/ALC, tributação regular e ajustes; conferir à parte.
- **Crédito presumido:** só base x percentual declarados.
- **Não confere:** vNF, vNFTot, ICMS, IPI, XSD, assinatura, autorização. Também não confere NCM.

**Código na tabela:** compara cada cClassTrib com a cópia datada da tabela da SVRS em assets/cclasstrib.csv (existência, vigência, modelo e percentual de redução). Diferença vira VERIFICAR, porque a cópia pode estar atrasada: confirmar na tabela atual; confirmado o erro, reter. Código existente não quer dizer código certo para a operação. Se o XML se declarar fictício ou de exemplo, dizer isso no começo, que ele não serve para lançar, e seguir com a conferência como exercício.

ARITMETICA_OK não confirma cClassTrib nem direito a crédito. O crédito depende também de regime, destinação e condições legais do comprador (LC 214/2025, arts. 47 a 49 e 57, a conferir na fonte). Item com diferimento, isenção ou alíquota zero, em regra, não gera crédito ao comprador (art. 49).

**Posso lançar?** Não, se houver divergência sem tratamento, homologação (tpAmb 2) ou protocolo de rejeição. Sem protocolo no arquivo ou com data incoerente: confirmar a autorização na SEFAZ antes. Preservar o XML; não enviar dados a sites externos.

Não instalar dependência sem autorização; se faltar, usar alternativa segura e declarar o limite. As saídas podem ter valores comerciais: manter privadas e anonimizar antes de compartilhar.

Para XSD, outros modelos ou XML de teste: documentos-fiscais.md. Para inventário, cálculo por CSV ou lote de cadastro: ferramentas.md.
