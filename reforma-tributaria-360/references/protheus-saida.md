# Protheus: saída com IBS, CBS e IS
Quem emite é responsável pelo cálculo; não há XML de terceiro em que se apoiar. Para as camadas da regra, status e filial, ler também protheus-configurador-tributos.md. Consulta ao TDN: 24/12/2026. Reabrir a página da fonte antes de afirmar release, campo ou data. A documentação não prova o que está instalado no cliente. [Tn] indica a fonte.

## Passo a passo
1. Listar as operações reais (CFOP × tipo de produto × perfil do cliente × UF), a partir do faturamento.
2. Agrupar por **tratamento tributário**, não por produto nem por cliente.
3. Importar a tabela cClassTrib vigente e criar uma escrituração por tratamento.
4. Reaproveitar a mesma regra de base quando a composição for igual.
5. Vincular perfis, vigência e status aprovado, por filial.
6. Rodar a Central de Diagnóstico até IBS e CBS ficarem verdes. [T2] Verde confirma configuração mínima, não enquadramento correto.
7. Emitir em homologação e conferir CST, cClassTrib, base, alíquota e total por item no XML.

## Roteiro por operação
CFOP, CST e cClassTrib dependem do caso e não são indicados aqui.

| Operação | Como montar | Conferir |
|---|---|---|
| Venda com tratamento padrão | uma base, uma alíquota por tributo e uma escrituração | total da nota e base sem tributos indevidos |
| Venda com redução | nova escrituração com o cClassTrib do tratamento | percentual de redução e alíquota efetiva no XML |
| Venda com diferimento | regra e escrituração próprias | diferimento por tributo e total resultante |
| Transferência, remessa, bonificação | não copiar a regra de venda | se há fato gerador e qual CST exige valores |
| Devolução de compra | espelhar a nota de origem | referência ao documento e ao item |
| Serviço | regra por código de serviço | município, retenções e grupo da NFS-e |

## Fontes (TDN TOTVS)
- [T2] Central de Diagnóstico, Configurações Mínimas: https://tdn.totvs.com/pages/viewpage.action?pageId=1027814147
