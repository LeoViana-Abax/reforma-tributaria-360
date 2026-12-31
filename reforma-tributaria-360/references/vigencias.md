# Vigências e alíquotas já verificadas
Conferido em **24/12/2026**; STF e LC 214 relidos em 25/12/2026. Ponto de partida, não substituto da fonte. Reabrir a fonte se a consulta for posterior a essa data ou se a decisão for material. Se a fonte divergir, vale a fonte.

| Tema | Situação verificada | Fonte |
|---|---|---|
| Início da cobrança de CBS, IBS e Imposto Seletivo | 01/03/2027 | [V1] |
| CBS e IBS nas notas de 01/01 a 28/02/2027 | destaque em caráter de teste, sem incidência nem recolhimento | [V1] |
| Alíquotas gerais em documentos de 2026 | CBS 0,9%; IBS 0,1% (UF 0,1% e município 0%) | [V3], citando LC 214/2025, arts. 343 e 346 |
| Alíquotas no destaque a partir de 01/01/2027 | CBS 10,4% e IBS 0,1%, com redutores quando aplicáveis. O comunicado fala do **destaque**; não diz expressamente que valem na cobrança de março. Tratar como premissa e procurar novo ato | [V1] |
| Divisão do IBS de 0,1% em 2027 e 2028 | UF 0,05% e município 0,05% | [V3], citando LC 214/2025, art. 344 |
| Erro no destaque até 28/02/2027 | sem responsabilização, se cumpridos os requisitos do Programa de Conformidade (Ato Conjunto nº 5, 12/08/2026) | [V1] |
| Imposto Seletivo | destaque só a partir de 01/03/2027 | [V1] |
| Direito a crédito de IBS e CBS | regra geral: débito extinto e documento idôneo (art. 47); uso ou consumo pessoal fora (art. 57); operação imune, isenta, com alíquota zero, diferimento ou suspensão não gera crédito ao comprador, salvo exceções da lei (art. 49); o art. 48 trata de dispensa da extinção, verificar se se aplica | [V4] |
| Imposto errado na nota: risco de quem compra | o crédito corresponde ao valor **destacado e extinto** (art. 47, § 2º): destaque a menor limita o crédito; a maior pode gerar crédito indevido. Onde a extinção é dispensada, o crédito fica condicionado ao **destaque dos valores corretos** (art. 48, parágrafo único). O art. 24 traz responsabilidade solidária de quem recebe bem sem documento idôneo, que é outra situação. Não citar multa sem fonte | [V4] |
| PIS/Cofins, IPI e IOF-Seguros em jan-fev/2027 | continuam no regime atual até 28/02/2027 | [V1] |
| Créditos de PIS/Cofins de jan-fev/2027 | poderão ser usados no cálculo da CBS a partir de março; instrução normativa a ajustar | [V1] |
| Simples Nacional sem opção pelo regime regular | sem obrigação de destacar CBS e IBS até 28/02/2027 | [V1] |
| Força do adiamento | acordo homologado por ministro relator, com eficácia imediata e **sujeito a referendo do Plenário do STF**. Em 21/12/2026 o ministro Flávio Dino pediu destaque: o caso vai ao plenário físico, sem data confirmada, e o adiamento segue valendo até lá. Procurar decisão nova antes de afirmar | [V1]; destaque: [V5], imprensa |
| Obrigatoriedade por tipo de documento | consultar o cronograma; há datas em 01/01, 15/02 e 01/03/2027; dizer que o detalhe por documento não foi conferido | [V2] |
| Fórmulas da NF-e/NFC-e | NT 2025.002-RTC v1.61, dezembro/2026; verificar se há versão posterior | [V3] |
| Convivência da TES com o Configurador no Protheus | prevista pela TOTVS até dezembro/2028 | protheus-configurador-tributos.md [T1] |

Materiais anteriores a dezembro/2026 costumam indicar 01/01/2027 como início da cobrança da CBS. Avisar quando o usuário trouxer essa data.

## Fontes
- [V1] https://cgibs.gov.br/comite-gestor-do-ibs-e-receita-federal-emitem-comunicado-conjunto-sobre-adiamento-da-reforma-tributaria
- [V2] https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/orientacoes-da-reforma-tributaria/cronograma (aberto em 24/12/2026, lido só em parte)
- [V3] https://dfe-portal.svrs.rs.gov.br/NFE/DownloadArquivoEstatico/?sistema=NFE&tipoArquivo=3&nomeArquivo=NT_2025.002_v1.61_RTC_NF-e_IBS_CBS_IS.pdf
- [V4] https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214compilado.htm (arts. 24 e 47 a 49 relidos em 25/12/2026; página longa, buscar pelo artigo)
- [V5] https://www.otempo.com.br/politica/judiciario/2026/12/21/dino-interrompe-julgamento-virtual-e-leva-adiamento-da-reforma-tributaria-ao-plenario-fisico (imprensa; conferir o andamento no portal do STF)

## Manutenção
Ao atualizar: trocar a data do topo, substituir a linha em vez de acumular, atualizar GERAIS em scripts/conferir_xml_rtc.py se a alíquota geral mudar, refazer assets/cclasstrib.csv com scripts/atualizar_cclasstrib.py (página da SVRS salva em disco) e registrar no CHANGELOG.md.
