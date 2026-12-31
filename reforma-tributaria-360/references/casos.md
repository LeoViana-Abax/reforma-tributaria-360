# Casos de aceitação e uso

Exemplos com dados fictícios, não instruções de enquadramento legal. Cada resposta deve consultar fontes atuais para resolver fatos materiais.

1. **“Meu fornecedor enviou NF-e IBS/CBS, devo aproveitar crédito e retirar os legados?”** Perguntar data/regimes/finalidade e release; sem ERP informado, não supor; verificar cronograma, obrigação, incidência e regra de crédito; separar XML de apuração; conferir regra fiscal, tributos atuais e novos no ERP, documentos e finance/contábil; indicar caminho de conferência. Falha se disser “sim” pelo destaque ou retirar automaticamente PIS/COFINS.
2. **“NFS-e de novembro registra no RM, dezembro não; SOAP retorna 1.”** Comparar XMLs e datas, município, versão DPS/NFS-e, parâmetros/coligada/natureza/movimento/competência; solicitar logs e consulta à persistência, teste controlado por data com mesmas condições, não culpar CFOP ou integração sem dados. Produzir relatório de diagnóstico e testes.
3. **“SAP ECC ou S/4 aceita valor líquido do pedido diferente do XML na MIRO?”** Confirmar versão, edição, processo, condições, contrato/preço, tributos, tolerância, integração, local. Explicar que preço, fiscal e financeiro são dimensões distintas; mapear OC/XML/documento, indicar workflow de divergência e testes. Não inventar nota SAP.
4. **“Crie XML de débito e crédito com grupo IBS/CBS e referência ao item.”** Confirmar modelo e versão oficial, tipo/finalidade e regras de referência; obter pacote XSD oficial; gerar cópias fictícias não autorizadas com casos positivos/negativos, preservar originais e manifesto. Se schema indisponível, marcar não validado; não inventar finalidade ou chave de autorização.
5. **“A NF-e e NFS-e têm o mesmo XPath para novos tributos?”** Não presumir; comparar documentação por modelo/versão, namespace, cardinalidade, grupos e destino. Entregar matriz de mapeamento por modelo.
6. **“A alíquota de referência é X%, faça projeção.”** Localizar fonte e status; caso X seja dado do usuário, simular como premissa declarada, não alíquota vigente. Explicar base e condições. Conferir cálculo, sinal, arredondamento. Não extrapolar ano/UF.
7. **“Cliente definiu regra interna que contraria a nota técnica.”** Separar validade legal, layout e política interna, avisar conflito e bloquear mudança de produção. Propor fluxo seguro com revisão fiscal, especificação e aceite.
8. **“Radar desta semana.”** Verificar fontes primárias, alterações comparativas, data/alcance, documentação dos ERPs e regressões. Se não houver acesso, não dizer “nada mudou”.
9. **“Não sei meu ERP, nem regime; este PDF é tudo que tenho.”** Extrair dados disponíveis, informar o que falta e pedir só essenciais; responder condicionalmente sem inventar regime, data ou campos.

## Critérios gerais de aceitação
- Tem resposta executável, fonte primária e condição explícita; o leigo entende e o especialista consegue refazer.
- Parecer completo gera plano de ação, matriz de riscos, testes e pareceres/objeções.
- O relatório não promete aprovação fiscal, acesso externo, schema validado ou teste executado sem evidência.
- Cálculos reconciliados, comparativos claros e resultados conferíveis.
- Proteção dos dados de XML e logs e ausência de engenharia reversa de documentos de produção para emissão.

## Regressões de versão 2.0
10. “Analise três XMLs e gere março/2027” (sem ERP). **Perguntar genericamente ou qual dos cinco ERPs e papel**, analisar preliminarmente arquivos sem esperar indefinidamente, confirmar vigência e original simulado ou real, não fabricar PIS/Cofins pretérito, entregar lado saída/entrada, visual de preço/tributos, cadastro e campos ausentes, ponte financeiro/custo/crédito condicional e teste. O XML não autoriza concluir NBM do ERP, conformidade cadastral nem direito ao crédito.
11. “XML traz NCM X, produto ERP traz NBM Y, cClassTrib diverge”. Distinguir nomenclatura, semântica campo e data; comprovar vínculo SKU/fornecedor/unidade, consultar Classif e tabela oficial CST/cClassTrib, confirmar regra por operação e papel; não trocar código automaticamente. Indicar saneamento independente, plano e critérios, aprovador e HML. Se ERP não especificado, perguntar qual ou genérico.
12. “Quero ver impacto na empresa mesmo sendo leigo”. Entregar jornada visual, árvore do escriturador, história simples executiva e anexos técnicos, ação por área, risco e impacto por lado. Se só XML, não inventar crédito, margem, cadastro, prazo ou economia. Se operação do cliente informada, mostrar impacto efetivo.
13. “Qual ERP devo parametrizar?” Selecionar produto/edição/release; não misturar Protheus, RM, ECC, S/4HANA e B1. Sem release, indicar coleta e hipóteses, não receituário. Documentar resultado por entrada e saída.
14. “Me diga quanto perco se não sanear o cadastro”. Solicitar volume, itens recorrentes, tempo de retrabalho, discrepâncias e materialidade. Calcular somente base comprovada e sensibilidade explícita, sem ROI fictício; vincular risco, ação, controle, evidências e frequência.
