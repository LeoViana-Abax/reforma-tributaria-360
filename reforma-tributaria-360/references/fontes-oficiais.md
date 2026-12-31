# Fontes oficiais e rastreabilidade

## Nível jurídico e fiscal (pontos de partida, não snapshot de vigência)
- Constituição/EC 132/2023: https://www.planalto.gov.br/ccivil_03/constituicao/emendas/emc/emc132.htm
- LC 214/2025, texto compilado: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214compilado.htm
- LC 227/2026: https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp227.htm
- Legislação consolidada, leis complementares, decretos, mensagens de veto e promulgação: https://www.planalto.gov.br/
- DOU: https://www.in.gov.br/ (publicações, retificações e atos conjuntos)
- Base RFB: https://www.gov.br/receitafederal/ ; buscar normas no sistema oficial de normas a partir do portal.
- Orientações RTC RFB: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/orientacoes-da-reforma-tributaria
- Cronograma RFB: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/orientacoes-da-reforma-tributaria/cronograma
- Fazenda: https://www.gov.br/fazenda/
- CGIBS: https://www.cgibs.gov.br/ (resoluções, atos conjuntos, serviços, orientações).
- CONFAZ: https://www.confaz.fazenda.gov.br/ (Ajustes SINIEF, convênios, protocolos; verificar adesão e legislação estadual).
- Senado: https://legis.senado.gov.br/ ; Câmara: https://www.camara.leg.br/ (tramitação, redação final; não confundir PL com norma).
- STF: https://portal.stf.jus.br/ ; STJ: https://www.stj.jus.br/ (inteiro teor, vigência/efeitos, decisão monocrática/colegiada, modulação e alcance; não aplicar decisão automaticamente).
- Simples Nacional: https://www8.receita.fazenda.gov.br/SimplesNacional/ ; consultar LC 123 e atos CGSN (vigência, opção e exceções).
- SEFAZ e legislação oficial de cada UF/setor; prefeitura e diário oficial do município relevante; confirmar competência e jurisdição.
- CFC: https://www.cfc.org.br/ ; CPC: https://www.cpc.org.br/ (normas e pronunciamentos contábeis, confirmar adoção e vigência; plano de contas é do cliente).

## Documentação técnica DF-e
- NF-e/NFC-e: https://www.nfe.fazenda.gov.br/portal/ (notas técnicas, MOC, XSD, regras, tabelas, eventos).
- CT-e e CT-e OS: https://www.cte.fazenda.gov.br/portal/
- SVRS: https://dfe-portal.svrs.rs.gov.br/ (portais de MDF-e, BP-e, NF3e, NFCom e outros modelos; tabelas de classificação tributária e documentos publicados conforme modelo).
- NFS-e Nacional: https://www.gov.br/nfse/pt-br/ ; documentação: https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica (DPS, leiautes, XSD, APIs, ADN, notas técnicas, versões de produção e testes).
- Para cada modelo consultar o portal emissor oficial (inclusive municipal, quando aplicável); conferir identidade do órgão e se a página trata do modelo exato. Não reutilizar schemas ou regras de outro DF-e.

## ERPs (fontes técnicas do fabricante; não legislação)
- TOTVS TDN: https://tdn.totvs.com/
- Central de Atendimento TOTVS: https://centraldeatendimento.totvs.com/
- Protheus, índice de FISA170 (validar módulo/release): https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036879251
- RM, preparação para RTC (validar release e confrontar datas com legislação superveniente): https://centraldeatendimento.totvs.com/hc/pt-br/articles/58342894395923
- SAP Help: https://help.sap.com/ ; SAP for Me https://me.sap.com/ (notas, disponibilidade e pré-requisitos, parte pode exigir credenciais); confirmar ECC, S/4HANA on-prem/private/cloud public ou B1, versão, feature pack, localization e módulos.
- Contas contábeis S/4HANA Cloud Public, exemplo de documentação específica de produto: https://help.sap.com/docs/SAP_S4HANA_CLOUD/ee9ee0ca4c3942068ea584d2f929b5b1/b0d58a4bce29450baf52be9a41e38787.html

Portais são pontos de partida. Se link mudou, achar página pelo portal oficial ou busca restrita ao domínio e abrir versão oficial vigente. Listagem não implica verificação exaustiva de todos os links. Não citar link genérico como evidência suficiente para proposição específica. Não usar blogs, imprensa, consultorias ou respostas de IA como fundamentação. Dados internos fornecidos são evidência do ambiente, não fonte normativa.

## Como comprovar uma afirmação
1. Formular pergunta com período, operação, regime e modelo; buscar o texto primário. Verificar redação consolidada, alteração posterior, veto, produção de efeitos e decisões aplicáveis.
2. Separar publicação, entrada em vigor, exigibilidade material, obrigação acessória, início/fim de tolerância, HML e PRD. Comparar versões NT/XSD/tabela, datas e escopo; não assumir que a última publicada está em PRD.
3. Resolver conflito pela hierarquia, competência, especificidade, temporalidade e abrangência. Comunicado/FAQ pode sinalizar mudança; localizar ato/decisão subjacente. No ERP, separar documentação funcional e comportamento observado.
4. Registrar evidência em tabela: ID | afirmação | órgão | título/número | artigo/seção/regra/célula | link direto | publicação/versão | vigência/ambiente e escopo | consulta (data, fuso) | status | observação. Fazer referências cruzadas por ID. Quando houver acesso parcial, registrar.
5. Status: CONFIRMADO por fonte primária aplicável; CONDICIONAL (premissa identificada); DIVERGENTE (fontes oficiais parecem conflitar; escalar); NÃO VERIFICADO (fonte indisponível/versão não confirmada). Distinguir proposta, regra futura, revogação e documento histórico.
6. Evitar copiar documentos longos; sintetizar e citar. Não utilizar data de captura de buscador como data de vigência.

### Caso de regressão temporal para toda atualização
Em 24/12/2026 a RFB publicou um comunicado conjunto com CGIBS sobre alteração do calendário da RTC: https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/dezembro/comunicado-conjunto-receita-federal-do-brasil-2013-rfb-e-comite-gestor-do-ibs-2013-cgibs . Tratar o link como **sinal histórico de alteração**, nunca como conclusão permanente. Consultar o acordo/decisão, atos subjacentes, cronograma corrente e alterações posteriores antes de aplicar qualquer data. Documentação ERP anterior pode estar desatualizada. Datas e alíquotas já verificadas ficam somente em vigencias.md, com a data da consulta; não repeti-las em outros arquivos.

## Índices complementares para a jornada e cadastro (abrir e revalidar)
- Classif/NCM (RFB) e Portal da Conformidade Fácil (SVRS): ver saneamento.md. Conferir NCM na data e descrição, CST/cClassTrib + indicadores + regência da operação; não confundir nomenclatura NBM do ERP com tag XML; não inferir tratamento de uma operação só pelo NCM.
- TOTVS Protheus exemplos de documentação de CFGTRIB/cClassTrib: https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521390241555 ; configuração híbrida: https://centraldeatendimento.totvs.com/hc/pt-br/articles/36447138801175 ; verificar escopo/release e alterações posteriores.
- TOTVS RM Tabela CST/cClassTrib: https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521471982099 ; Serviço de Tributação CBS/IBS: https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521495075091 ; verificar versão, release e parametrização.
- SAP ECC pricing procedimento RVXBRA (exemplo específico, não assumir universal): https://help.sap.com/docs/SAP_ERP/063e7e5f4d7f4fc0be08565793a9b941/ec2c92b2e0a941a786fb71bc8cdfb5fb.html
- S/4HANA compras (tax situation): https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/83fb257602634259bf40b22d80c1f563/44a1340f4e644e2ea796475cacc02476.html ; vendas: https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/83fb257602634259bf40b22d80c1f563/be49e84fe7ea4ff6956386a7b6e77f40.html ; valores não estatísticos: https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/83fb257602634259bf40b22d80c1f563/ba014e247804481aaab61ae5206e0c9b.html . Verificar edição, versão e cronograma vigente; nem todo comportamento se aplica a todas edições.
- B1 localização BR, determinação de código de imposto material: https://help.sap.com/docs/SAP_BUSINESS_ONE/4228b3b6daa64784b4eed1ff2d9a350e/e7c7403269184e57b69ae679ece54933.html ; serviços: https://help.sap.com/docs/SAP_BUSINESS_ONE/4228b3b6daa64784b4eed1ff2d9a350e/fcc2023f23d84b0284ef9d2ae05e4c7d.html . Essas referências documentam localização, não confirmam recursos RTC específicos; validar disponibilidade/release/FP/PL/notas.
