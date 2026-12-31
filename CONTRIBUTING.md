# Como contribuir

## Antes de tudo
**Este repositório é público.** Não envie XML real, CNPJ, chave de acesso, nome de cliente ou valores de notas. Troque por dados fictícios.

## Relatar um erro
Abra uma Issue com o modelo **Resposta errada**. O que mais ajuda é a fonte oficial que mostra o certo.

## Propor uma mudança
1. Crie uma branch e altere só o necessário.
2. Regra fiscal, data ou alíquota precisa de **fonte oficial, com link e data da consulta**. Notícia serve de pista, não de prova.
3. Tela ou rotina de ERP precisa da documentação do fabricante e da versão. Não copie textos longos: resuma e coloque o link.
4. Registre a mudança em `reforma-tributaria-360/CHANGELOG.md`.
5. Rode as verificações:

```
pip install -r reforma-tributaria-360/scripts/requirements.txt
python ferramentas/verificar_repositorio.py
cd reforma-tributaria-360/scripts
python testar_conferencia.py
python testar_ferramentas.py
python testar_saneamento.py
python testar_entrega_v3.py
```

6. Abra o Pull Request. Mudança de regra fiscal precisa da revisão de um fiscalista; mudança de script, de alguém técnico.

Ao enviar uma contribuição, você concorda que ela entra sob a mesma licença do projeto, a Apache 2.0.

## Casos de teste
Casos do dia a dia são muito bem-vindos, sempre refeitos com dados fictícios. O gabarito fica em `reforma-tributaria-360/evals/casos-gabarito.json`. O campo `validado_por` só é preenchido por quem realmente validou.
