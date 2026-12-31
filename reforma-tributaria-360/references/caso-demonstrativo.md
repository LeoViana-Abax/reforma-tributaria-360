# Exemplo resolvido: uma nota de compra com três tratamentos
**Tudo é fictício:** empresas, produtos, valores e operação foram inventados. NCM 00000000 e os cClassTrib 200999 e 510999 são marcadores, não códigos oficiais. O XML é um recorte didático, não valida no XSD e não pode ser transmitido. As alíquotas seguem vigencias.md; a redução de 60% e o diferimento de 100% são premissas do exemplo.

Arquivos: [nota-1-coerente.xml](../assets/caso-demonstrativo/nota-1-coerente.xml) e [nota-2-com-erro.xml](../assets/caso-demonstrativo/nota-2-com-erro.xml).

## Pergunta
"Recebi a nota 2. Posso aceitar os valores do XML no meu ERP?"

## Resposta no modo Rápido
**Ainda não.** A CBS do item 2 está em R$ 52,00 e deveria ser R$ 20,80. A nota informa redução de 60% e alíquota efetiva de 4,16%, mas calculou o valor com 10,4%.

**Por quê.** Com redução, o valor usa a alíquota efetiva: 500,00 × 4,16% = 20,80 (NT 2025.002-RTC v1.62). O total da nota acompanha o erro, então conferir só o total não o revela.

**O que fazer agora**
1. Escrituração: não classificar a nota; registrar a divergência do item 2.
2. Fiscal: confirmar se a redução vale para esse produto e essa operação.
3. Compras: pedir ao fornecedor a correção pelo meio legal cabível.
4. TI: não alterar o XML nem digitar outro valor para "fechar".

**O que pode mudar a resposta:** se a redução não se aplicar, o erro está na redução informada, e não no valor.

## Conferência
| Item | Base | Tratamento | CBS esperada | Nota 1 | Nota 2 |
|---|---|---|---|---|---|
| 1 | 1.000,00 | padrão | 104,00 | 104,00 | 104,00 |
| 2 | 500,00 | redução de 60% | 20,80 | 20,80 | **52,00** |
| 3 | 800,00 | diferimento de 100% | 0,00 (diferido 83,20) | 0,00 | 0,00 |
| Total | 2.300,00 | | 124,80 | 124,80 | **156,00** |

IBS nas duas notas: 1,00 + 0,20 + 0,00 = 1,20.

## O que o exemplo ensina
- **Aceitar o XML sem conferir** levaria R$ 31,20 a mais para o livro. Por isso o caminho C de erp.md, que vale para qualquer ERP.
- **Conferência aritmética não basta.** A nota 1 fecha e, mesmo assim, não prova que a redução é devida nem que há crédito.
- **O que falta para falar de crédito:** regime do comprador, destinação de cada item e condições legais.
