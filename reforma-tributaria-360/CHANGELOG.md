# Histórico
## 3.8 beta (25/12/2026)
- Aviso de validade: se a conferência das fontes tiver mais de 30 dias, a skill diz isso e reabre a fonte. O conferidor de XML avisa o mesmo sobre a cópia da tabela de cClassTrib.
- Relato de erro: a skill monta um texto pronto, sem dados reais, para a pessoa publicar no repositório oficial.
- Licença Apache 2.0, com LICENSE e NOTICE dentro da skill.
- Versão identificada como beta até a validação por fiscalista e o teste com notas reais.
## 3.7 (25/12/2026)
- Conferência de XML passa a acusar: alíquota diferente da geral na data (2026 e 2027), cClassTrib que não consta na tabela oficial, fora da vigência ou com percentual de redução diferente do da tabela. Usa a cópia datada assets/cclasstrib.csv, com 173 códigos da SVRS. Viram VERIFICAR, não RETER.
- scripts/atualizar_cclasstrib.py: renova essa cópia e lista os cClassTrib ligados a um NCM.
- Tela mostra os cClassTrib do lote, data futura, chave inválida e arquivo declarado fictício. Corrigido o valor "-0.00".
- Diferença só no total da nota aparece no motivo. Cancelamento sem retorno da SEFAZ sai como "sem comprovante de registro".
- Mensagem ao fornecedor: números das notas no assunto e texto mais simples; no rascunho, cancelamento, protocolo e chave ficam só com o Fiscal; aviso se a planilha for de versão anterior.
- Guias: destaque no STF, risco de quem compra com imposto errado (LC 214, arts. 47 e 48), do NCM ao cClassTrib, regra que não calcula em qualquer ERP e conflito entre o guia da Senior e o comunicado oficial sobre a alíquota de janeiro e fevereiro.
## 3.6 (25/12/2026)
- Mensagem pronta ao fornecedor, uma por CNPJ, a partir da planilha do lote. Só entram as pendências liberadas pelo Fiscal; sem liberação, sai apenas como rascunho.
- Planilha com a coluna "Orientação do Fiscal ao fornecedor". Nota de homologação passa a começar pelo Fiscal, como as demais.
## 3.5 (25/12/2026)
- Conferência de lote com planilha de trabalho (--xlsx): decisão por nota, pendências com responsável e andamento, fornecedores e alíquotas. Aceita pasta e até 5.000 arquivos.
- Reconhece nota repetida, mesma chave com conteúdo diferente e evento de cancelamento no lote.
- Acusa emissão no futuro e chave de acesso inválida.
- Dois novos indícios de causa: diferimento não descontado e diferença de centavos.
- Corrigida a leitura de pastas com caminho longo no Windows, que omitia arquivos sem avisar.
## 3.4 (25/12/2026)
- Fluxo por responsável substitui o sketchnote no Pacote: uma faixa por área, ordem das etapas e onde o processo trava. Entradas antigas precisam trocar a seção sketchnote por fluxo.
- Novo erp.md: método para qualquer ERP, três formas de tratar o XML, perguntas ao fabricante, testes e o limite da skill em cada sistema. O Protheus passa a ser um dos detalhamentos, não o padrão.
- Exemplo resolvido sem ERP definido e três casos de avaliação novos (ERP não informado, SAP S/4HANA e Senior).
- Páginas oficiais da Senior e da SAP sobre a reforma, com data de consulta.
## 3.3 (24/12/2026)
- Primeiro Pacote completo gerado de ponta a ponta com o caso fictício; correções abaixo vieram dele.
- Novo gerar_documentos.py: PDF e Word a partir da mesma análise.
- Novo limpar_metadados.py: tira nome de usuário e caminho do computador de planilhas e documentos.
- Visuais marcam em vermelho o valor divergente.
- Vigências: regras de crédito (LC 214/2025, arts. 47 a 49 e 57), não responsabilização até 28/02/2027 e ressalva sobre a alíquota de março.
## 3.2 (24/12/2026)
- Conferidor de XML mostra resumo agrupado por problema, com indício de causa; o detalhe por item fica em arquivo.
- Guias de Protheus e de ferramentas divididos por assunto, para ler só o necessário.
- Guias do Pacote completo reescritos sem repetição; narrativa-visual.md incorporado a entregaveis.md.
- Regras de economia de contexto no núcleo.
## 3.1 (24/12/2026)
- Resposta curta passa a ser o padrão; o pacote com vários arquivos só sai quando pedido.
- Autoria em uma linha no fim dos documentos, sem apresentar o autor como responsável pela análise.
- Regras para citar ferramentas, com vínculo declarado e alternativas.
- Nova referência de Protheus: Configurador de Tributos, saída, entrada por XML e roteiro por operação.
- Novo conferidor de IBS e CBS por item, com redução, diferimento, devolução e crédito presumido.
- Corrigida a validação XSD no Windows.
- Estudo de caso com dados reais removido e substituído por exemplo fictício.
- Tabela de vigências datada e 12 casos de avaliação de resposta.
