#!/usr/bin/env python3
"""Inventário privado, limitado e não destrutivo de XML/ZIP DF-e; não confirma autorização."""
import argparse, hashlib, json, re, sys, zipfile
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import url2pathname
from lxml import etree

MAX_XML = 16 * 1024 * 1024
MAX_FILES = 500
MAX_TOTAL = 128 * 1024 * 1024
MAX_FIELDS = 10000
NUM = re.compile(r"[-+]?\d{1,25}(?:\.\d{1,12})?\Z")
# Apenas campos numéricos candidatos, não uma lista de tags oficialmente válidas.
CODES = {"mod", "tpAmb", "finNFe", "tpNFDebito", "tpNFCredito", "CST", "CSOSN",
         "cClassTrib", "NCM", "CFOP", "cTribNac", "cTribMun", "cNBS", "cStat"}
GROUPS = {"imposto", "impostos", "tributos", "IBSCBS", "IBSCBSTot", "IS", "ICMS",
          "IPI", "PIS", "COFINS", "ISSQN", "total", "valores", "trib", "gIBSCBS",
          "gIBSUF", "gIBSMun", "gCBS", "gTribRegular", "gDif", "gRed"}
AMOUNT = re.compile(r"(?:v|p|q)(?:BC|IBS|CBS|IS|ICMS|IPI|PIS|COFINS|ISS|FCP|Tot|Prod|NF|Desc|Frete|Seg|Outro|Ret|Serv|Trib|Dif|Red|Cred|Aliq|AdRem|UnCom|Com|Tribut|liq|Liq|Valor)[A-Za-z0-9_]*\Z", re.I)
VERSION = re.compile(r"\d{1,4}(?:\.\d{1,4}){0,3}\Z")

class ConfinedResolver(etree.Resolver):
    def __init__(self, root):
        self.root = root.resolve()
    def resolve(self, url, public_id, context):
        # No Windows, "C:\\..." seria lido como esquema de URL "c".
        if re.match(r"[A-Za-z]:[\\/]", url):
            url = Path(url).as_uri()
        u = urlparse(url)
        if u.scheme not in ("", "file") or u.netloc:
            raise OSError("Importação de schema fora do diretório local negada.")
        p = Path(url2pathname(u.path))
        if not p.is_absolute():
            p = self.root / p
        p = p.resolve()
        if not p.is_relative_to(self.root) or not p.is_file():
            raise OSError("Dependência de schema ausente ou fora da raiz.")
        return self.resolve_filename(str(p), context)

def parser():
    return etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False,
                           dtd_validation=False, recover=False, huge_tree=False)

def load_schema(schema, root):
    schema = schema.resolve()
    root = (root or schema.parent).resolve()
    if not schema.is_relative_to(root) or not schema.is_file():
        raise ValueError("XSD deve estar dentro da raiz autorizada.")
    p = parser()
    p.resolvers.add(ConfinedResolver(root))
    # Proibir DTD em todas dependências XSD no diretório delimitado.
    for f in root.rglob("*.xsd"):
        if f.is_symlink() or not f.resolve().is_relative_to(root):
            raise ValueError("XSD por link simbólico não permitido.")
        if f.stat().st_size > MAX_XML:
            raise ValueError("XSD excede limite.")
        d = etree.parse(str(f), p)
        if d.docinfo.doctype:
            raise ValueError("DTD em XSD não permitido.")
    doc = etree.parse(str(schema), p)
    if doc.docinfo.doctype:
        raise ValueError("DTD em XSD não permitido.")
    return etree.XMLSchema(doc), hashlib.sha256(schema.read_bytes()).hexdigest()

def local(el): return etree.QName(el).localname

def path(el):
    parts=[]
    while el is not None and isinstance(el.tag, str):
        tag=local(el)
        pos=1
        prev=el.getprevious()
        while prev is not None:
            if isinstance(prev.tag, str) and prev.tag == el.tag: pos+=1
            prev=prev.getprevious()
        parts.append(f"{tag}[{pos}]")
        el=el.getparent()
    return "/" + "/".join(reversed(parts))

def inspect(data, ident, schema=None, schema_hash=None):
    report={"id":ident,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),
            "xml_bem_formado":False,"xsd":"NAO_VALIDADO","autorizacao":"NAO_VERIFICADA",
            "assinatura":"NAO_VERIFICADA","regras_negocio":"NAO_VERIFICADAS"}
    try:
        root=etree.fromstring(data, parser())
        if root.getroottree().docinfo.doctype:
            report["problema"]="DTD negado; XML não analisado."
            return report
    except (etree.XMLSyntaxError, ValueError):
        report["problema"]="XML inválido ou excede limites do parser."
        return report
    report["xml_bem_formado"]=True
    q=etree.QName(root)
    report["raiz"]=q.localname
    # Namespace de origem pode ser arbitrário; limitar tamanho.
    report["namespace"]=(q.namespace or "")[:200]
    versoes=[]
    for el in root.iter():
        if not isinstance(el.tag,str): continue
        for k in ("versao","version"):
            v=el.get(k)
            if v and VERSION.fullmatch(v) and {"elemento":local(el),"versao":v} not in versoes:
                versoes.append({"elemento":local(el),"versao":v})
    report["versoes_declaradas"]=versoes
    if schema is not None:
        report["xsd_hash_arquivo_entrada"]=schema_hash
        report["xsd"]="VALIDADO" if schema.validate(root) else "INVALIDO"
        # Mensagens completas do validador podem conter identificadores pessoais.
        report["erros_xsd"]=[{"linha":e.line,"tipo":e.type_name} for e in list(schema.error_log)[:100]]
    fields=[]
    for el in root.iter():
        if not isinstance(el.tag,str) or len(el): continue
        name=local(el)
        if name not in CODES and not AMOUNT.fullmatch(name):
            continue
        if len(fields)>=MAX_FIELDS:
            report["campos_truncados"]=True
            break
        val=(el.text or "").strip()
        # Nenhum texto livre ou atributo identificador (chave, nome, CPF/CNPJ) é exportado.
        fields.append({"caminho_local":path(el),"namespace_elemento":(etree.QName(el).namespace or "")[:200],
                       "campo":name,"estado":"VAZIO" if not val else ("NUMERICO" if NUM.fullmatch(val) else "OMITIDO_NAO_NUMERICO"),
                       "valor":val if NUM.fullmatch(val) else None})
    report["campos_candidatos"]=fields
    report["observacao"]="Caminhos usam nomes locais/indexação por irmãos de mesma tag; verificar namespace e semântica. Ausência de campo no inventário não prova ausência no XML. Valores podem ser sensíveis."
    return report

def entries(paths, max_files=MAX_FILES, max_total=MAX_TOTAL, nomes=None):
    """Rende (id, bytes). nomes, se informado, recebe id -> nome do arquivo (pode conter a chave da nota)."""
    nomes={} if nomes is None else nomes
    count=total=0
    for p in paths:
        if p.suffix.lower()==".zip":
            with zipfile.ZipFile(p) as z:
                infos=[i for i in z.infolist() if not i.is_dir() and i.filename.lower().endswith(".xml")]
                if len(infos)+count>max_files: raise ValueError("Limite de arquivos XML excedido.")
                for i in infos:
                    name=i.filename.replace("\\","/")
                    if name.startswith("/") or ".." in name.split("/") or re.match(r"^[A-Za-z]:",name):
                        raise ValueError("Caminho de ZIP potencialmente perigoso.")
                    if i.file_size>MAX_XML or total+i.file_size>max_total: raise ValueError("Limite de bytes XML excedido.")
                    with z.open(i) as src:
                        data=src.read(MAX_XML+1)
                    if len(data)>MAX_XML or total+len(data)>max_total: raise ValueError("Limite de bytes XML excedido.")
                    count+=1;total+=len(data);nomes[f"E{count:04d}"]=name.split("/")[-1]
                    yield f"E{count:04d}",data
        elif p.suffix.lower()==".xml":
            if count>=max_files or p.stat().st_size>MAX_XML or total+p.stat().st_size>max_total:
                raise ValueError("Limite de arquivos/bytes excedido.")
            with p.open("rb") as f: data=f.read(MAX_XML+1)
            if len(data)>MAX_XML or total+len(data)>max_total: raise ValueError("Limite de bytes XML excedido.")
            count+=1;total+=len(data);nomes[f"E{count:04d}"]=p.name
            yield f"E{count:04d}",data
        else: raise ValueError("Entrada deve ser .xml ou .zip.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs",nargs="+",type=Path)
    ap.add_argument("--schema",type=Path,help="XSD de entrada exato, já obtido no portal oficial")
    ap.add_argument("--schema-root",type=Path,help="Diretório local do pacote XSD")
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    if args.out.exists(): ap.error("Saída já existe; não substituir arquivos.")
    if args.out.suffix.lower()!=".json": ap.error("Saída deve ser JSON.")
    try:
        schema,h=load_schema(args.schema,args.schema_root) if args.schema else (None,None)
        reports=[inspect(b,i,schema,h) for i,b in entries(args.inputs)]
        if not reports: raise ValueError("Nenhum XML encontrado.")
        with args.out.open("x",encoding="utf-8") as f:
            json.dump({"documentos":reports,"limites":"Inventário técnico; não conclusão legal, nem autorização. XSD de entrada é aplicado a todos os documentos desta execução."},f,ensure_ascii=False,indent=2)
        print(f"{len(reports)} XML(s) inventariado(s).")
    except (OSError,ValueError,zipfile.BadZipFile,etree.LxmlError,RuntimeError):
        print("Falha na inspeção: verifique acesso, limites, integridade do ZIP e dependências do XSD; nenhuma validação confirmada.",file=sys.stderr)
        return 2
    return 0

if __name__=="__main__": sys.exit(main())
