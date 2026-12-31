#!/usr/bin/env python3
"""Reusable charts, not fiscal calculations. Accept reviewed, anonymized data; never create invented values.
Creates PNGs and a manifest for inclusion in DOCX/PDF; optional numerical visuals only when data provided.
"""
import argparse, json, math, textwrap
from pathlib import Path
from decimal import Decimal, InvalidOperation
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

NAVY="#183D54"; TEAL="#176B5B"; PALE="#E8F2EF"; LIGHT="#ECF1F4"; AMBER="#A65B09"; RED="#9F3030"; GRAY="#526674"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":NAVY,"axes.labelcolor":NAVY,"xtick.color":GRAY,"ytick.color":GRAY,"axes.spines.top":False,"axes.spines.right":False})
def money(x): return f"R$ {x:,.2f}".replace(",","@").replace(".",",").replace("@",".")
def num(v):
    if v is None or isinstance(v,bool): raise ValueError("Valor numérico obrigatório e não booleano.")
    try: q=Decimal(str(v))
    except InvalidOperation as e: raise ValueError("Valor inválido.") from e
    if not q.is_finite() or abs(q)>Decimal("100000000000000"): raise ValueError("Valor inválido/fora do limite.")
    return q
def label(x,max_len=54):
    if not isinstance(x,str) or not x.strip() or len(x)>max_len: raise ValueError(f"Rótulo obrigatório, máximo {max_len} caracteres.")
    return x.strip()
def diagram(title, nodes, edges, out, subtitle):
    fig,ax=plt.subplots(figsize=(11,6.3)); ax.set_xlim(0,11);ax.set_ylim(0,6.4);ax.axis("off")
    ax.text(.15,6.18,title,fontsize=17,weight="bold",va="top")
    ax.text(.15,5.72,subtitle,fontsize=10,color=GRAY,va="top")
    for a,b,caption in edges:
        x,y,w,h,*_=nodes[a]; x2,y2,w2,h2,*_=nodes[b]
        c=(x+w/2,y+h/2);d=(x2+w2/2,y2+h2/2)
        dx=d[0]-c[0];dy=d[1]-c[1]
        if abs(dx)>abs(dy): start=(x+w if dx>0 else x,c[1]); end=(x2 if dx>0 else x2+w2,d[1])
        else: start=(c[0],y+h if dy>0 else y);end=(d[0],y2 if dy>0 else y2+h2)
        ax.add_patch(FancyArrowPatch(start,end,arrowstyle="-|>",mutation_scale=14,linewidth=1.3,color=GRAY,shrinkA=2,shrinkB=2))
        if caption:
            mx=(start[0]+end[0])/2;my=(start[1]+end[1])/2
            ax.text(mx+(.17 if abs(dx)<=abs(dy) else 0),my+(.13 if abs(dx)>abs(dy) else 0),caption,fontsize=8,ha="center",va="center",bbox=dict(facecolor="white",edgecolor="none",pad=0.6))
    for x,y,w,h,t,kind in nodes.values():
        fill={"normal":LIGHT,"action":PALE,"warn":"#FFF1DB","risk":"#FBECEC"}[kind]
        color={"normal":NAVY,"action":TEAL,"warn":AMBER,"risk":RED}[kind]
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.035,rounding_size=.10",facecolor=fill,edgecolor=color,linewidth=1.15))
        ax.text(x+w/2,y+h/2,textwrap.fill(t,width=max(15,int(w*8.3))),ha="center",va="center",fontsize=9.2,color=color,weight="medium")
    fig.savefig(out,dpi=185,bbox_inches="tight",facecolor="white");plt.close(fig)

def generic(out):
    nodes={
      "commercial":(.25,4.25,2.1,.86,"Saída: pedido, preço e contrato","normal"),
      "master":(3.05,4.25,2.1,.86,"Produto, cliente e regra fiscal","warn"),
      "xml":(5.85,4.25,2.1,.86,"Cálculo e emissão do XML","action"),
      "receive":(8.65,4.25,2.1,.86,"Entrada: captura e identificação","normal"),
      "check":(8.65,2.48,2.1,.86,"XML × pedido × cadastro × regra","warn"),
      "desk":(5.85,2.48,2.1,.86,"Escrituração e verificação no ERP","action"),
      "finance":(3.05,2.48,2.1,.86,"Contabilidade, crédito e financeiro","action"),
      "exception":(8.65,.62,2.1,.86,"Divergência: escalar e tratar","risk"),
      "close":(.25,2.48,2.1,.86,"Conciliação e evidência de conclusão","action"),
      "data":(5.85,.62,2.1,.86,"Sanear cadastro / regra com aprovação","warn")
    }
    edges=[("commercial","master",""),("master","xml",""),("xml","receive",""),("receive","check",""),("check","desk","OK"),("desk","finance",""),("finance","close",""),("check","exception","Diverge"),("exception","data","")]
    diagram("Uma operação, dois lados: pontos de controle",nodes,edges,out/"01_jornada.png","Fluxo genérico proposto — adapte a operação, não é evidência de processo real.")
    nodes={
       "start":(4.05,4.5,2.9,.82,"XML recebido: validar modelo, data e vínculo","normal"),
       "match":(4.05,3.10,2.9,.82,"Cadastro, pedido e tratamento fiscal compatíveis?","warn"),
       "yes":(.35,1.54,2.7,.89,"Prosseguir no fluxo aprovado; conferir registro","action"),
       "no":(4.15,1.54,2.7,.89,"Identificar causa e encaminhar ao responsável","risk"),
       "unknown":(7.95,1.54,2.7,.89,"Solicitar informação; não presumir crédito ou valor","warn"),
       "after":(4.15,.18,2.7,.84,"Corrigir pelo meio permitido; revalidar em HML","action")
    }
    edges=[("start","match",""),("match","yes","Sim"),("match","no","Não"),("match","unknown","Incerto"),("no","after","")]
    diagram("Como decidir diante de uma divergência",nodes,edges,out/"02_decisao.png","Checklist genérico; nenhuma alteração automática de XML autorizado.")
    nodes={
       "p":(.35,4.15,2.6,.85,"Produto ou serviço e descrição técnica","normal"),
       "n":(4.2,4.15,2.6,.85,"NCM/NBM: sentido, classificação e vigência","warn"),
       "o":(.35,2.45,2.6,.85,"Operação, papel, local, regime e finalidade","normal"),
       "r":(4.2,2.45,2.6,.85,"Regra fiscal vigente e evidências","warn"),
       "c":(8.05,2.45,2.6,.85,"CST + cClassTrib conforme tratamento","action"),
       "calc":(8.05,.80,2.6,.85,"Cálculo, grupos XML e validação fiscal","action")
    }
    edges=[("p","n",""),("n","r",""),("o","r",""),("r","c",""),("c","calc","")]
    diagram("Classificação do produto não é classificação da operação",nodes,edges,out/"03_classificacao.png","A mesma mercadoria pode ter tratamentos diferentes conforme operação; confirmar a norma e a versão.")
def waterfall(info,out):
    comps=info.get("componentes",[])
    titulo=label(info["titulo"]); contexto=label(info["contexto"],110); tipo=label(info["tipo"],25)
    if tipo not in ("OBSERVADO","SIMULADO"): raise ValueError("tipo deve ser OBSERVADO ou SIMULADO.")
    if len(comps)<2 or len(comps)>7: raise ValueError("Informe 2 a 7 componentes coerentes da mesma grandeza.")
    vals=[num(c["valor"]) for c in comps]; names=[label(c["rotulo"],26) for c in comps]; total=num(info["total"])
    if sum(vals)!=total: raise ValueError("Waterfall: soma dos componentes não fecha com total.")
    marcas=[c.get("destaque",False) is True for c in comps]
    starts=[]; curr=Decimal(0)
    for v in vals: starts.append(curr);curr+=v
    fig,ax=plt.subplots(figsize=(10.2,4.8))
    for i,(v,start) in enumerate(zip(vals,starts)):
        ax.bar(i,float(abs(v)),bottom=float(min(start,start+v)),color=RED if marcas[i] else TEAL if v>=0 else AMBER,width=.64)
        ax.text(i,float(max(start,start+v)),money(v),ha="center",va="bottom",fontsize=9)
        if i+1<len(vals): ax.plot([i+.32,i+.68],[float(start+v)]*2,color=GRAY,lw=.8,ls="--")
    ax.bar(len(vals),float(total),color=NAVY,width=.64)
    ax.text(len(vals),float(total),money(total),ha="center",va="bottom",fontsize=10,weight="bold")
    ax.set_xticks(list(range(len(vals)+1)),[textwrap.fill(n,15) for n in names]+["Total"])
    ax.set_ylabel("Valor (R$)");ax.grid(axis="y",alpha=.15);ax.set_axisbelow(True);ax.margins(y=.18)
    ax.set_title(titulo+"  |  "+tipo,loc="left",fontweight="bold",pad=18)
    fig.text(.12,.01,contexto,fontsize=8,color=GRAY)
    fig.tight_layout(rect=(0,.055,1,1));fig.savefig(out,dpi=190,facecolor="white");plt.close(fig)
def compare(info,out):
    titulo=label(info["titulo"]);contexto=label(info["contexto"],110)
    periods=[label(v,27) for v in info["rotulos_cenarios"]]
    if len(periods)!=2: raise ValueError("Comparativo exige exatamente dois cenários comparáveis.")
    entries=info["casos"]
    if not 1<=len(entries)<=8: raise ValueError("Comparativo exige 1 a 8 casos.")
    names=[label(e["rotulo"],27) for e in entries]
    # Missing cases must be excluded explicitly by analyst; no fabrication or silently zeroing.
    before=[num(e["anterior"]) for e in entries]; after=[num(e["novo"]) for e in entries]
    if any(v<0 for v in before+after):raise ValueError("Comparativo de total não aceita valores negativos.")
    fig,ax=plt.subplots(figsize=(10.3,4.8));xs=list(range(len(entries)));w=.35
    for vals,shift,c,period in [(before,-w/2,"#A7B9C5",periods[0]),(after,w/2,TEAL,periods[1])]:
        bars=ax.bar([x+shift for x in xs],[float(v) for v in vals],w,color=c,label=period)
        for bar,v in zip(bars,vals): ax.text(bar.get_x()+bar.get_width()/2,bar.get_height(),money(v),ha="center",va="bottom",fontsize=8,rotation=0 if len(entries)<4 else 45)
    ax.set_xticks(xs,[textwrap.fill(n,14) for n in names]);ax.set_title(titulo,loc="left",fontweight="bold",pad=16)
    ax.set_ylabel("Valor (R$)");ax.legend(loc="upper left",frameon=False);ax.margins(y=.22);ax.grid(axis="y",alpha=.16);ax.set_axisbelow(True)
    fig.text(.12,.01,contexto,fontsize=8,color=GRAY);fig.tight_layout(rect=(0,.05,1,1));fig.savefig(out,dpi=190,facecolor="white");plt.close(fig)
def coverage(audit,out):
    data=audit["contagem_entidade"]
    if not data:return False
    labels=list(data);statuses=sorted({s for d in data.values() for s in d})
    fig,ax=plt.subplots(figsize=(10,4.8)); offsets=[0]*len(labels)
    colors={"COINCIDE_OBSERVADO":TEAL,"DIVERGENCIA_OBSERVADA":RED,"NAO_AVALIADO":"#999999","NAO_APLICAVEL":"#C9D4D8","AMBIGUO":AMBER,"SEM_DADO":"#BE8753","SEM_EVIDENCIA":"#9077A4","SEM_COMPARADOR":"#7C96A5"}
    for s in statuses:
        vals=[data[e].get(s,0) for e in labels]
        if any(not isinstance(v,int) or v<0 for v in vals):raise ValueError("Contagem inválida.")
        ax.barh(labels,vals,left=offsets,color=colors.get(s,GRAY),label=s.replace("_"," ").lower())
        for j,v in enumerate(vals):
            if v:ax.text(offsets[j]+v/2,j,str(v),ha="center",va="center",fontsize=9,color="white" if s not in ("NAO_APLICAVEL","SEM_COMPARADOR") else NAVY)
        offsets=[a+b for a,b in zip(offsets,vals)]
    ax.set_xlabel("Campos contextualizados (contagem, não quantidade de cadastros)");ax.set_title("Qualidade comparativa: dados analisados e lacunas",loc="left",fontweight="bold")
    ax.legend(bbox_to_anchor=(0,-.21),loc="upper left",ncol=3,frameon=False,fontsize=8);fig.tight_layout();fig.savefig(out,dpi=190,bbox_inches="tight",facecolor="white");plt.close(fig);return True
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("json",type=Path);ap.add_argument("--out",type=Path,required=True);ap.add_argument("--audit-json",type=Path)
    a=ap.parse_args()
    data=json.loads(a.json.read_text(encoding="utf-8"));a.out.mkdir(parents=True,exist_ok=False)
    generic(a.out);notes=[]
    if data.get("waterfall"):waterfall(data["waterfall"],a.out/"04_composicao.png")
    else:notes.append("Sem composição numérica verificada; mostrar a estrutura de cálculo sem inventar valores.")
    if data.get("comparativo"):compare(data["comparativo"],a.out/"05_comparativo.png")
    else:notes.append("Sem cenários comparáveis informados; não criar barras com números hipotéticos sem identificação.")
    if a.audit_json:coverage(json.loads(a.audit_json.read_text(encoding="utf8")),a.out/"06_qualidade.png")
    else:notes.append("Sem auditoria de cadastro; apresentar mapa de disponibilidade/solicitação de exportações.")
    (a.out/"manifesto.json").write_text(json.dumps({"visuais":sorted(p.name for p in a.out.glob("*.png")),"lacunas":notes,"instrucao":"Diagramas genéricos são ponto de partida. Adaptar títulos, atores, decisões e legenda ao caso real; não confundir com evidência do cliente."},ensure_ascii=False,indent=2),encoding="utf-8")
if __name__=="__main__":main()
