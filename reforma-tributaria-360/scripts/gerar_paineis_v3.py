#!/usr/bin/env python3
"""Render three Portuguese panels from reviewed case text; does not decide tax rules or certify language."""
import argparse, json, textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

NAVY="#183D54"; TEAL="#176B5B"; PALE="#E7F3F0"; LIGHT="#EAF0F4"; AMBER="#945616"; RED="#A63232"; GRAY="#51636D"; WHITE="#FFFFFF"
COLORS={"OBSERVADO":(LIGHT,NAVY),"CONDICIONAL":("#FFF2DD",AMBER),"PENDENTE":("#FFF2DD",AMBER),"BLOQUEADO":("#FDEBE9",RED),"DIVERGENTE":("#FDEBE9",RED),"PROPOSTO":(PALE,TEAL),"SIMULADO":(PALE,TEAL)}
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":NAVY})

def val(v,limit=180):
    if not isinstance(v,str) or not v.strip() or len(v)>limit or any(ord(c)<32 for c in v):
        raise ValueError("Texto obrigatório sem quebras de linha, limite de "+str(limit)+" caracteres.")
    return v.strip()

def card(ax,x,y,w,h,fill=WHITE,edge="#D1DDE3"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.12,rounding_size=1.0",facecolor=fill,edgecolor=edge,linewidth=1.0))

def fit(ax,x,y,w,h,s,size=16,min_size=10,color=NAVY,weight="normal",align="left"):
    """Wrap by measured glyph width; fail rather than clip when text can't fit."""
    s=val(s,400)
    fig=ax.figure; fig.canvas.draw(); renderer=fig.canvas.get_renderer()
    origin=ax.transData.transform((x,y)); end=ax.transData.transform((x+w,y+h))
    maxw=abs(end[0]-origin[0]); maxh=abs(end[1]-origin[1])
    from matplotlib.font_manager import FontProperties
    for fs in range(size,min_size-1,-1):
        fp=FontProperties(family="DejaVu Sans",size=fs,weight=weight)
        lines=[]; line=""
        for word in s.split(" "):
            trial=(line+" "+word).strip()
            tw=renderer.get_text_width_height_descent(trial,fp,ismath=False)[0]
            if tw>maxw and line: lines.append(line); line=word
            else: line=trial
        if line: lines.append(line)
        if any(renderer.get_text_width_height_descent(l,fp,ismath=False)[0]>maxw for l in lines): continue
        label=ax.text(x if align=="left" else x+w/2,y,"\n".join(lines),ha=align,va="top",fontsize=fs,weight=weight,color=color,linespacing=1.25)
        fig.canvas.draw()
        bb=label.get_window_extent(renderer=renderer)
        if bb.height<=maxh+1 and bb.width<=maxw+1: return
        label.remove()
    raise ValueError("Texto longo demais para manter legibilidade: "+s[:60])

def arrow(ax,x,y,x2,y2):
    ax.add_patch(FancyArrowPatch((x,y),(x2,y2),arrowstyle="-|>",color=TEAL,mutation_scale=16,lw=1.4,shrinkA=1,shrinkB=1))

def canvas(c,titulo,subtitle,compacto=False):
    fig,ax=plt.subplots(figsize=(16,9));fig.subplots_adjust(left=0,right=1,bottom=0,top=1)
    ax.set_xlim(0,100);ax.set_ylim(0,100);ax.axis("off");fig.patch.set_facecolor("#F8FAFB")
    fit(ax,4,97,92,5,"REFORMA TRIBUTÁRIA 360°",12,11,TEAL,"bold")
    if compacto: fit(ax,4,92,92,6,titulo,26,18,NAVY,"bold"); fit(ax,4,85,92,4,subtitle,14,11,GRAY)
    else: fit(ax,4,91,92,10,titulo,29,20,NAVY,"bold"); fit(ax,4,79,92,7,subtitle,15,11,GRAY)
    ax.plot([4,96],[10,10],color="#D1DDE3",lw=1)
    fit(ax,4,8,92,5,c["rodape"],12,10,GRAY)
    return fig,ax

def save(fig,p):
    fig.savefig(p,dpi=180,facecolor=fig.get_facecolor());plt.close(fig)

def infographic(c,out):
    fig,ax=canvas(c,c["infografico"]["titulo"],c["contexto"])
    cards=c["infografico"]["destaques"]
    if len(cards)!=3: raise ValueError("Infográfico exige três destaques factuais/condicionais.")
    for i,d in enumerate(cards):
        x=4+i*31.1; color=COLORS[d["status"]]
        card(ax,x,43,29.7,29,WHITE)
        fit(ax,x+1.5,69,26.7,4,d["status"],10,10,color[1],"bold")
        fit(ax,x+1.5,63,26.7,10,d["valor"],28,16,color[1],"bold")
        fit(ax,x+1.5,52,26.7,8,d["explicacao"],14,11,GRAY)
    fit(ax,4,38,92,5,"O que fazer agora",20,17,NAVY,"bold")
    acts=c["infografico"]["acoes"]
    if len(acts)!=3: raise ValueError("Informe três ações.")
    for i,t in enumerate(acts):
        x=4+i*31.1; card(ax,x,13,29.7,19,PALE)
        fit(ax,x+1.5,29,26.7,14,t,15,11,TEAL,"bold")
    save(fig,out/"06_Infografico.png")

def rota(a,b,ocupado):
    """Caminho em cotovelo entre (linha,coluna); None se atravessar outra caixa."""
    (la,ca),(lb,cb)=a,b
    if cb==ca: return "vertical" if abs(la-lb)==1 or not any((l,ca) in ocupado for l in range(min(la,lb)+1,max(la,lb))) else None
    if cb<ca: return None
    if not any((lb,k) in ocupado for k in range(ca+1,cb)): return "sai"    # desce logo após a origem
    if not any((la,k) in ocupado for k in range(ca+1,cb)): return "chega"  # desce logo antes do destino
    return None

def fluxo(c,out):
    """Raias: uma faixa por área, tempo da esquerda para a direita."""
    f=c["fluxo"]; areas=[val(x,24) for x in f["areas"]]; steps=f["etapas"]
    if not 2<=len(areas)<=5 or len(set(areas))!=len(areas): raise ValueError("Fluxo exige de 2 a 5 áreas, sem repetir.")
    if not 3<=len(steps)<=10: raise ValueError("Fluxo exige de 3 a 10 etapas.")
    pos=[]
    for i,s in enumerate(steps,1):
        if s["area"] not in areas: raise ValueError(f"Etapa {i}: área fora da lista.")
        k=s["coluna"]
        if isinstance(k,bool) or not isinstance(k,int) or not 1<=k<=7: raise ValueError(f"Etapa {i}: coluna de 1 a 7.")
        q=(areas.index(s["area"]),k)
        if q in pos: raise ValueError(f"Etapa {i}: posição já ocupada.")
        pos.append(q)
    fig,ax=canvas(c,f["titulo"],c["contexto"],True)
    topo,base,x0,nome=79.5,20,4,11.5; alt=(topo-base)/len(areas); n=max(k for _,k in pos)
    passo=(96-x0-nome)/n; w=passo-2.7; h=alt-2
    for i,nm in enumerate(areas):
        y=topo-(i+1)*alt
        ax.add_patch(plt.Rectangle((x0,y),92,alt,facecolor=WHITE if i%2 else "#F1F5F7",edgecolor="#D1DDE3",lw=.8))
        fit(ax,x0+1,y+alt/2+1.6,nome-1.5,alt/2,nm,13,10,TEAL,"bold")
    X=lambda k:x0+nome+(k-1)*passo+1.35
    Y=lambda l:topo-(l+1)*alt+1
    for i,s in enumerate(steps):
        for d in s.get("depois_de",[]):
            if isinstance(d,bool) or not isinstance(d,int) or not 1<=d<=len(steps) or d==i+1: raise ValueError(f"Etapa {i+1}: depois_de inválido.")
            a,b=pos[d-1],pos[i]; r=rota(a,b,set(pos))
            if r is None: raise ValueError(f"Seta {d} para {i+1} volta ou atravessa outra etapa; reposicione ou descreva o retorno no texto.")
            if r=="vertical":
                m=X(a[1])+w/2; arrow(ax,m,Y(a[0]) if b[0]>a[0] else Y(a[0])+h,m,Y(b[0])+h if b[0]>a[0] else Y(b[0])); continue
            ya,yb=Y(a[0])+h/2,Y(b[0])+h/2; g=X(a[1])+w+1.35 if r=="sai" else X(b[1])-1.35
            ax.plot([X(a[1])+w,g,g],[ya,ya,yb],color=TEAL,lw=1.4,solid_capstyle="round"); arrow(ax,g,yb,X(b[1]),yb)
    for i,(s,(l,k)) in enumerate(zip(steps,pos),1):
        st=s.get("status"); fc,tc=COLORS[st] if st else (WHITE,NAVY)
        card(ax,X(k),Y(l),w,h,fc,tc if st else "#9FB2BD")
        fit(ax,X(k)+.7,Y(l)+h-.6,w-1.7,2.4,f"{i} • {st}" if st else str(i),10,8,tc,"bold")
        fit(ax,X(k)+.7,Y(l)+h-3.1,w-1.7,h-3.4,s["texto"],12,10,NAVY)
    card(ax,4,12,92,5.5,"#FDEBE9",RED)
    fit(ax,5,16.3,90,4,"Onde o processo trava: "+val(f["trava"],150),14,11,RED,"bold")
    save(fig,out/"07_Fluxo_Responsaveis.png")

def mapa(c,out):
    fig,ax=canvas(c,c["mapa"]["titulo"],c["contexto"])
    names=["EVIDÊNCIA / CAMPO","REGRA / CONDIÇÃO","IMPACTO OPERACIONAL","CONTROLE / ACEITE"]
    xs=[4,27.5,51,74.5]; w=21.5
    for x,n in zip(xs,names): fit(ax,x,72,w,6,n,12,10,TEAL,"bold")
    rows=c["mapa"]["linhas"]
    if len(rows)!=3: raise ValueError("Mapa exige três trilhas relevantes; documentar lacunas em vez de inventar.")
    for i,r in enumerate(rows):
        y=49-i*18; status=r["status"]; fc,tc=COLORS[status]
        vals=[r["evidencia"],r["regra"],r["impacto"],r["controle"]]
        headers=[r["id"]+"  •  "+status,"Condição","Quem / o que muda","Como provar"]
        for j,(x,txt) in enumerate(zip(xs,vals)):
            card(ax,x,y,w,15,fc if j==0 else WHITE)
            fit(ax,x+1,y+13.5,w-2,3.6,headers[j],10,10,tc if j==0 else TEAL,"bold")
            fit(ax,x+1,y+9.5,w-2,8.5,txt,13,10,NAVY)
            if j<3: arrow(ax,x+w,y+7.5,xs[j+1],y+7.5)
    save(fig,out/"08_Mapa_Rastreabilidade.png")

def render(c,out):
    for k in ("contexto","rodape"):val(c[k],200)
    if "fluxo" not in c: raise ValueError("Falta a seção fluxo, que substituiu sketchnote na versão 3.4; ver assets/entrada_paineis_v3.json.")
    out.mkdir(parents=True,exist_ok=False)
    infographic(c,out);fluxo(c,out);mapa(c,out)
    (out/"paineis_texto.json").write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding="utf-8")

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("json",type=Path);ap.add_argument("--out",type=Path,required=True);a=ap.parse_args()
    render(json.loads(a.json.read_text(encoding="utf-8")),a.out)
