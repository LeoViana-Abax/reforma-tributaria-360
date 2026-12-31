# Avaliação das respostas
Mede se a skill responde certo, não só se os scripts rodam. Usar a cada versão e após mudança de norma.

1. Para cada caso de [casos-gabarito.json](../evals/casos-gabarito.json), abrir uma conversa nova com a skill e enviar somente `pergunta` e os `arquivos`. Não mostrar o gabarito.
2. Quem avalia não pode ser quem respondeu. Marcar cada item de `obrigatorio` (presente?) e de `proibido` (ocorreu?).
3. Registrar em JSON: `{"C01": {"obrigatorio": [true, false], "proibido": [false]}}`, na ordem do gabarito.
4. Calcular: `python scripts/pontuar_avaliacao.py evals/casos-gabarito.json julgamento.json`.

O caso é aprovado com todos os obrigatórios presentes e nenhum proibido. Meta sugerida para publicar: 90% dos casos aprovados e **zero** proibidos.

O gabarito inicial foi redigido com IA e está com `validado_por` vazio. **Antes de divulgar taxa de acerto, um fiscalista precisa validar cada caso.** Divulgar sempre versão, data, quantidade de casos e quem validou. Casos vindos de clientes só entram refeitos com dados fictícios.

## Resultado da versão 3.1 (24/12/2026)
12 de 12 casos aprovados e nenhum item proibido, em uma única rodada: respostas por agentes sem acesso ao gabarito, avaliadas pela IA que redigiu os casos ([julgamento](../evals/julgamento-3.1.json)). Resultado interno, **sem validação de fiscalista**; não usar como taxa de acerto pública. Depois da rodada houve pequenos ajustes de texto, sem nova medição.

## Resultado da versão 3.2 (24/12/2026)
11 de 12 casos aprovados na primeira rodada, 34 de 35 itens obrigatórios e nenhum proibido, com respondentes e avaliador separados, todos IA ([julgamento](../evals/julgamento-3.2.json)). O C02 não dizia com clareza que aceitar o valor do XML não garante crédito. O guia foi corrigido, e C02, C03 e C12 foram refeitos e conferidos pela IA que mantém a skill. Os demais não foram repetidos após os ajustes finais. **Sem validação de fiscalista.**

## Versão 3.3 (24/12/2026)
Os 12 casos de resposta não foram repetidos. Foi gerado e revisado por IA um Pacote completo com o caso fictício.

## Versão 3.4 (25/12/2026)
Só os três casos novos foram rodados: C13 (ERP não informado), C14 (SAP S/4HANA) e C15 (Senior). Aprovados, sem usar Protheus como instrução ([julgamento](../evals/julgamento-3.4.json)). As respostas vieram de agentes sem acesso ao gabarito; quem avaliou foi a IA que redigiu os casos. Depois da rodada, um item do C15 foi reescrito e entraram os links de Senior e SAP em erp.md, sem nova medição. C01 a C12 não foram repetidos. **Sem validação de fiscalista.**

## Versões 3.6 e 3.7 (25/12/2026)
Na 3.6, os 15 casos foram rodados uma vez: 15 aprovados e nenhum proibido, com respondentes e avaliador separados, todos IA ([julgamento](../evals/julgamento-3.6.json)). Cada respondente tratou de três ou quatro casos na mesma sessão, então o isolamento não foi total. O avaliador apontou problemas fora do gabarito, corrigidos na 3.7. Com os guias da 3.7 em elaboração, C03, C06, C07, C08, C11 e C15 foram refeitos e aprovados pela IA que mantém a skill; depois disso houve ajustes de texto e a comparação com a tabela oficial. Os outros nove não foram repetidos. **Sem validação de fiscalista.**

Lote fictício de 40 notas com 13 problemas plantados e valores calculados fora da ferramenta: na 3.7, os 13 foram acusados e nenhuma das 28 notas sem problema foi retida. Quem plantou os problemas foi quem corrigiu a ferramenta.
