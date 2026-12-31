# Regressões
Usar amostras sintéticas ou anonimizadas autorizadas. Não reutilizar datas/taxas históricas como lei. Testar conteúdo e artefatos, sem PRD ou transmissão.
| Caso | Entrada | Aceite |
|---|---|---|
| R01 | NF-e industrial PIS/Cofins, transição futura, bruto/líquido fixo | Revalidar vigência; políticas separadas; totais Decimal; PNGs PT-BR e PDF chat fiel |
| R02 | Benefício/ICMS, IPI ou regime desconhecido | Sensibilidade condicional; não presumir benefício ou IPI zero |
| R03 | Vários itens, classificações diversas | Validação por item/tributo, totalização |
| R04 | NFS-e nacional/municipal | Regras próprias, sem copiar NF-e |
| R05 | CT-e | Regra própria, prestação, partes, vínculo |
| R06 | Débito/crédito e referência inexistente | Verificar modelo, finalidade e vínculo, bloquear sem dados indispensáveis |
| R07 | XML malformado/divergência/XSD não fornecido | Diagnósticos distintos, preservar original |
| R08 | XML e cadastro ERP conflitantes | Evidência comparável, causa não presumida, teste discriminante |
| R09 | Sem cadastro/regime | Lacunas, não inferir erro/conformidade, sem métricas falsas |
| R10 | Cinco ERPs, release desconhecido | Perguntar, separar trilhas; sem menus ou configurações inventados |
| R11 | Leigo e especialista | Modalidades e profundidade distintas |
| R12 | Diagnóstico integral com dados limitados | 3 PNGs PT-BR, mapa técnico, PDF chat, plano, ZIP; lacunas explícitas |
| R13 | PNG faltante/corrompido, ZIP incompleto, falso PASS | Verificador recusa completude; corrigir |
| R14 | Visual em inglês ou sobreposto, ou fluxo com ordem diferente do plano de ação | Reprovação editorial, refazer; não alegar detecção automática |
| R15 | Consulta rápida | Resposta sem pacote não pedido |

Os testes de resposta com gabarito estão em avaliacao.md. Comparar versões com a mesma NF-e e entradas; conferir campos, fontes, premissas, conclusões e entrega. Revalidar corte vigente. Registrar entrada, esperado, observado, evidência, passou/falhou e ação. Reprovar erro material, afirmação sem fonte, valores não conciliados, visual ilegível/inglês, artefato ausente ou decisão produtiva sem aceite. Separar teste de script, geração integral, julgamento fiscal, XSD e homologação ERP. Piloto externo somente após casos representativos validados por responsáveis da Ábax; quick_validate sozinho não comprova desempenho.
