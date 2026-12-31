# Reforma Tributária 360°

Skill gratuita para o Claude que ajuda a entender e aplicar o IBS, a CBS e o Imposto Seletivo. Responde dúvidas com fonte e data, confere notas em XML e orienta a preparação do ERP.

> **Apoio ao Fiscal.** Auxilia o Fiscal na conferência e não substitui a análise final do especialista. Veja [como ela foi testada](reforma-tributaria-360/references/avaliacao.md).

## O que ela faz
- **Responde dúvidas** sobre vigência, alíquota, crédito e classificação, separando o que é norma, hipótese e pendência.
- **Confere NF-e e NFC-e**, uma ou em lote. Recalcula IBS e CBS por item e gera uma planilha com o que reter, por quê e quem resolve.
- **Prepara a mensagem ao fornecedor**, só depois da liberação do Fiscal. Não envia nada.
- **Orienta a configuração do ERP.** O método vale para qualquer sistema.

| ERP | Profundidade hoje |
|---|---|
| TOTVS Protheus | passo a passo do Configurador de Tributos, entrada e saída |
| Senior ERP XT | resumo e páginas oficiais do fabricante |
| TOTVS RM, SAP ECC, S/4HANA e Business One | roteiro de diagnóstico, sem passo a passo de tela |
| Outros | método geral |

## O que ela não faz
- Não é parecer jurídico, não confirma direito a crédito e não autoriza lançar nota.
- Não confere ICMS, IPI, NCM, total geral da nota, CT-e nem NFS-e.
- Tem pouca profundidade em monofásico, Zona Franca, Imposto Seletivo e regimes específicos.

## Como instalar
1. Baixe o arquivo `reforma-tributaria-360-vX.Y.zip` na página [Releases](https://github.com/LeoViana-Abax/reforma-tributaria-360/releases).
2. No Claude, ative a execução de código e criação de arquivos em **Configurações > Recursos** (Settings > Capabilities).
3. No menu **Plugins**, clique em **Add > Upload plugin** e envie o zip, sem extrair. Se o seu menu mostrar **Customize**, o caminho é Skills > + > Create skill > Upload a skill. Os nomes podem variar; veja a [ajuda oficial](https://support.claude.com/en/articles/12512180-use-skills-in-claude). No Claude Code, extraia a pasta em `~/.claude/skills/`.
4. Pergunte, por exemplo: *"A CBS começa a ser cobrada quando?"* ou envie um XML e peça *"Confira esta nota"*.

Dê preferência ao zip de **Releases**. O botão "Code > Download ZIP" traz o repositório inteiro, não a skill pronta.

## Exemplos
Tudo em [`exemplos/`](exemplos/) é fictício: [lote de notas e planilha](exemplos/lote/) e [mensagens ao fornecedor](exemplos/mensagens/).

## Seus dados
- A skill não tem rastreamento e não avisa ninguém quando é usada.
- Os arquivos que você envia são tratados pelo Claude, conforme as condições da sua conta. Verifique a política da sua empresa antes de enviar notas reais.
- **Nunca publique aqui XML real, CNPJ, chave de acesso ou valores de notas.** Tudo neste repositório é público.

## Achou um erro?
Abra uma [Issue](https://github.com/LeoViana-Abax/reforma-tributaria-360/issues/new/choose) com a pergunta, a resposta recebida, o que seria o certo e a fonte. Mudança de norma também pode ser avisada por lá. Veja [como contribuir](CONTRIBUTING.md).

## Está atualizada?
As fontes têm data de consulta em [vigencias.md](reforma-tributaria-360/references/vigencias.md). Cada revisão semanal fica registrada em [docs/registro-revisoes.md](docs/registro-revisoes.md), mesmo quando nada muda. As mudanças de cada versão estão no [histórico](reforma-tributaria-360/CHANGELOG.md).

## Licença
[Apache 2.0](LICENSE). Você pode usar, adaptar e distribuir, inclusive em empresas, mantendo a licença e os avisos de autoria do arquivo [NOTICE](NOTICE) e indicando o que mudou. Sem garantia. A licença não dá direito de usar a marca da Ábax como se ela aprovasse a sua versão.

## Quem fez
Metodologia criada por [Leonardo Viana](https://www.linkedin.com/in/leonardo-vasco-viana-oliveira/), da [Ábax Sistemas](https://abaxsistemas.com.br/). A Ábax vende soluções de automação fiscal; a skill funciona sem elas.

Projeto independente, sem vínculo com Anthropic, TOTVS, SAP, Senior ou órgãos públicos. As marcas são de seus donos.
