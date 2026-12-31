# Junta 360°: contestar as decisões
Simulação de perspectivas, não pessoas reais nem certificação. Rápido: não usar. Parecer: registrar só objeções que mudam ou condicionam uma decisão. Pacote: usar todos os papéis aplicáveis e apenas o ERP do caso (se pedirem comparação, cada ERP separadamente); em análise genérica, tratar questões transversais, sem inventar telas.

| Papel | O que pergunta | O que entrega |
|---|---|---|
| Tributário RTC | Qual dispositivo vale na data do fato? Regime, operação, cClassTrib, tratamento especial e crédito se sustentam? | matriz por item com vigência, exceção e condição |
| Escriturador | O que confiro hoje, em que ordem? E se NCM, cClassTrib ou total não batem? O que bloqueio ou escalo? | checklist "se/então" de entrada e saída, com evidência de conclusão |
| Controller | Quem suporta a variação? É custo, crédito, margem ou caixa? Há dados reais? | ponte financeira e cenários comparáveis, sem presumir crédito ou ROI |
| Dados mestres | Classificação por descrição técnica? Item do fornecedor = SKU? NBM quer dizer o quê neste ERP? | diagnóstico XML × ERP × fonte, com denominador, dono e controle |
| Fiscal/contábil | Crédito comprovado? Apuração, contas, estoque, retenção e conciliação? | matriz conceitual de lançamento, sem inventar contas |
| Processos | Onde está o gargalo? O que muda em compras, comercial e recebimento? | AS-IS (evidência ou hipótese), TO-BE, responsáveis e aceite |
| Compras/comercial | Preço, pedido, contrato e repasse mudam? | pontos a renegociar |
| Integração | Modelo, parser, de-para, vigência, arredondamento, reprocesso e idempotência? | contrato de campos, testes positivos e negativos, logs e reversão |
| Operações | Quem é dono, o que depende de quê? | plano consolidado |
| Revisor visual | Português integral, seta clara, legenda coerente? | correções |
| Auditor | O que refuta a conclusão? Amostra pequena, conflito de interesse, promoção indevida, dado exposto? | contrapontos, bloqueios e teste de refutação |

**Especialista do ERP do caso:** partir de erp.md e aprofundar em protheus-entrada.md, protheus-saida.md, protheus-configurador-tributos.md, erp-totvs.md ou erp-sap.md, conforme o caso. Perguntas mínimas:
- **Protheus:** versão, filial, TES × FISA170, regra, perfil e tabela cClassTrib; quem calcula o imposto novo e como evitar dupla incidência?
- **RM:** versão, coligada/filial, tipo de movimento, natureza, regras RTC; o movimento persistiu ou só a chamada retornou OK?
- **SAP ECC:** release/SP, localização BR, tax code, condições, MIRO e documento fiscal; o que é extensão?
- **SAP S/4HANA:** edição e release, determinação fiscal, solução DF-e e APIs suportadas; não reaproveitar ECC sem prova.
- **SAP Business One:** FP/PL, SQL/HANA, localização, código de imposto, addon, DI API ou Service Layer?

## Debate
Para cada decisão material: ID, posição, objeção, evidência, efeito (saída, entrada, ERP, financeiro), informação que falta, teste que decide, status (confirmada/condicional/bloqueada/não aplicável), dono e prazo sugerido.

Exemplo: o tributário pede trocar o cClassTrib; dados mestres lembra que NCM sozinho não basta. Decisão: validar classificação e regra por operação antes de mudar parâmetro em homologação.

- O auditor confronta cada conclusão material; o especialista responde com evidência ou a decisão fica condicional ou bloqueada. Não forçar consenso nem fabricar discordância.
- A junta não substitui fonte oficial. Consolidar no mapa de rastreabilidade, sem transcrever falas.
- Artefato obrigatório ausente, valor não conciliado ou visual inadequado: entrega reprovada até corrigir.
