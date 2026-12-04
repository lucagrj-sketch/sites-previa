#!/usr/bin/env python3
"""Gera a prévia profissional de um negócio a partir de um arquivo JSON.
Uso: python3 -I <clone>/gerar_pro.py dados.json --saida <pasta> [--substituir]
Campos obrigatórios: slug, nome. Todo o resto é opcional; só use dados confirmados.
  destaque    parte final do nome em destaque       subtitulo  ex. "Lava jato e estacionamento"
  frase       título da abertura                    descricao  texto da abertura
  endereco, bairro, cidade                          nota "4,9", avaliacoes 150
  horarios    {"semana":["08:00","18:00"],"sabado":["08:00","14:00"],"domingo":null}
  cor         cor de destaque, ex. "#ffd214"
  capa        URL https de foto horizontal          capa_posicao ex. "20% 50%"
  logo        recorte {"url","w","h","corte":[x0,x1,y0,y1]} (frações da imagem)
  servicos    [{"nome","descricao","foto":URL,"posicao":"50% 50%","borrar":[esq,topo,larg,alt em %]}]
  antes_depois [{"titulo","antes":recorte,"depois":recorte}]
  equipe      recorte                               equipe_texto
  demo        true = modelo de demonstração com dados fictícios
"""
import argparse, datetime, json, os, re, sys
from html import escape
from urllib.parse import quote_plus

AQUI = os.path.dirname(os.path.abspath(__file__))
a = argparse.ArgumentParser()
a.add_argument("dados"); a.add_argument("--saida", required=True); a.add_argument("--substituir", action="store_true")
a = a.parse_args()
d = json.load(open(a.dados, encoding="utf-8"))
slug = d.get("slug", ""); nome = d.get("nome", "")
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug) or slug == "index" or not nome:
    sys.exit("slug (minúsculas e hífens, não 'index') e nome são obrigatórios")
if os.path.exists(os.path.join(AQUI, slug + ".html")) and not a.substituir:
    sys.exit(f"{slug}.html já existe. Se for o mesmo negócio, use --substituir; se não, outro slug.")
e = lambda v: escape(str(v), quote=True)
def url(u):
    if not str(u).startswith("https://") or any(c in str(u) for c in " \"'<>()"):
        sys.exit("URL de foto inválida: " + str(u))
    return e(u)
def pos(v):
    return v if re.fullmatch(r"\d{1,3}% \d{1,3}%", str(v)) else "50% 50%"
def recorte(r, alt, cls=""):
    x0, x1, y0, y1 = map(float, r["corte"]); w, h = x1 - x0, y1 - y0
    return (f'<span class="rec {cls}" style="aspect-ratio:{w*float(r["w"])/(h*float(r["h"])):.4f}"><img src="{url(r["url"])}" alt="{e(alt)}" '
            f'style="width:{100/w:.3f}%;left:{-x0/w*100:.3f}%;top:{-y0/h*100:.3f}%"></span>')

base = open(os.path.join(AQUI, "modelo-previa.txt"), encoding="utf-8").read()
fontes = "\n".join(re.findall(r"@font-face\{[^}]*\}", base))
css = open(os.path.join(AQUI, "estilo-pro.css"), encoding="utf-8").read()
cor = d.get("cor", "")
if re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
    css += f":root{{--amarelo:{cor}}}"

demo = bool(d.get("demo"))
dest = d.get("destaque", "")
completo = f"{nome} {dest}".strip()
sub = d.get("subtitulo", "Estética automotiva")
cidade = d.get("cidade", "Juiz de Fora (MG)")
bairro = d.get("bairro", "")
end = d.get("endereco", "")
servicos = d.get("servicos") or [
    {"nome": "Lavagem detalhada", "descricao": "Sugestão de serviço. Vocês confirmam."},
    {"nome": "Polimento", "descricao": "Sugestão de serviço. Vocês confirmam."},
    {"nome": "Higienização interna", "descricao": "Sugestão de serviço. Vocês confirmam."}]
# Logo fictícia, só do modelo de demonstração.
LOGO_DEMO = ('<svg viewBox="0 0 250 62" role="img" aria-label="Logo Lava Jato Modelo" style="display:block;width:100%;height:auto">'
    '<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M4 38C12 37 16 24 29 19C40 15 53 17 64 27" stroke="#fff" stroke-width="3.6"/>'
    '<path d="M2 47C22 41 46 41 68 36" style="stroke:var(--amarelo)" stroke-width="4.5"/>'
    '<path d="M12 55C28 51 44 51 58 48" style="stroke:var(--amarelo)" stroke-width="2.4"/></g>'
    '<circle cx="21" cy="39" r="4.5" fill="#fff"/><circle cx="52" cy="35" r="4.5" fill="#fff"/>'
    '<path d="M55 2C55 2 63 11 63 15.500000A8 8 0 0 1 47 15.500000C47 11 55 2 55 2Z" style="fill:var(--amarelo)"/>'
    '<g transform="skewX(-9)" style="font-family:var(--titulo)">'
    '<text x="82" y="26" fill="#fff" font-size="21" textLength="150" lengthAdjust="spacingAndGlyphs">LAVA JATO</text>'
    '<text x="83" y="49" style="fill:var(--amarelo)" font-size="25" textLength="167" lengthAdjust="spacingAndGlyphs">MODELO</text></g>'
    '<text x="74" y="60" fill="#c9c9c2" font-size="8.4" textLength="164" lengthAdjust="spacing" style="font-family:var(--texto)">ESTÉTICA AUTOMOTIVA</text></svg>')
marca = recorte(d["logo"], "Logo " + completo) if d.get("logo") else LOGO_DEMO if demo else f'<span class="marca">{e(nome)} <b>{e(dest)}</b><small>{e(sub)}</small></span>'

if d.get("capa"):
    capa = f'<img src="{url(d["capa"])}" alt="Espaço de {e(completo)}" style="object-position:{pos(d.get("capa_posicao",""))}">'
else:
    hexes = "".join(f'<path d="M{x} {y}l30 -17 30 17v34l-30 17-30-17z"/>' for y in (30, 81, 132) for x in range(-30 + (30 if y == 81 else 0), 840, 60))
    capa = f'<svg class="luzes" viewBox="0 0 800 600" preserveAspectRatio="xMidYMin slice" aria-hidden="true"><g fill="none" stroke="#e9eefc" stroke-width="3" opacity=".5">{hexes}</g></svg>'

ICONES = [
    '<path d="M24 6C24 6 12 21 12 30a12 12 0 0 0 24 0C36 21 24 6 24 6Z"/><path d="M18 31a6 6 0 0 0 5 6"/>',
    '<path d="M22 8l4 11 11 4-11 4-4 11-4-11-11-4 11-4z"/><path d="M37 30v10M32 35h10"/>',
    '<path d="M17 7h9a4 4 0 0 1 4 4l2 18H16L13 11a4 4 0 0 1 4-4Z"/><path d="M13 33h23a4 4 0 0 1 0 8H17a4 4 0 0 1-4-4z"/>']
cards = []
for s in servicos:
    if s.get("foto"):
        f = f'<img src="{url(s["foto"])}" alt="{e(s["nome"])}" loading="lazy" style="object-position:{pos(s.get("posicao",""))}">'
        if s.get("borrar"):
            l, t, w, h = map(float, s["borrar"])
            f += f'<span class="borrao" aria-hidden="true" style="left:{l}%;top:{t}%;width:{w}%;height:{h}%"></span>'
    else:
        f = f'<span class="vaga"><svg viewBox="0 0 48 48" aria-hidden="true">{ICONES[len(cards) % 3]}</svg></span>'
    cards.append(f'<article class="card"><div class="foto">{f}</div><div class="t"><h3>{e(s["nome"])}</h3><p>{e(s.get("descricao",""))}</p><a href="#orcamento" data-p="{e(s["nome"])}">Pedir orçamento</a></div></article>')

pares = ""
if d.get("antes_depois"):
    for p in d["antes_depois"]:
        pares += (f'<div class="par"><h3>{e(p["titulo"])}</h3><div class="dois"><figure>{recorte(p["antes"], p["titulo"]+" antes")}<figcaption>Antes</figcaption></figure>'
                  f'<figure>{recorte(p["depois"], p["titulo"]+" depois")}<figcaption>Depois</figcaption></figure></div></div>')
    legenda = "Trabalhos feitos aqui."
elif demo:
    pares = '<div class="par"><h3>Polimento</h3><div class="dois"><figure><span class="ilu antes"></span><figcaption>Antes</figcaption></figure><figure><span class="ilu"></span><figcaption>Depois</figcaption></figure></div></div>'
    legenda = "Ilustração. No seu site entram as fotos dos seus trabalhos."
antes = f'<section class="escuro" id="resultados"><div class="w sec"><h2>Antes e depois</h2><p class="sub">{legenda}</p><div class="pares">{pares}</div></div></section>' if pares else ""

equipe = ""
if d.get("equipe"):
    equipe = f'<section class="w sec sobre">{recorte(d["equipe"], "Equipe de "+completo, "eq")}<div><h2>Quem cuida do seu carro</h2><p class="sub">{e(d.get("equipe_texto","Atendimento direto com a nossa equipe."))}</p></div></section>'

hoje = datetime.date.today()
mes = "jan fev mar abr mai jun jul ago set out nov dez".split()[hoje.month - 1]
info = []
if d.get("nota") and d.get("avaliacoes"):
    info.append(f'<li><strong>{e(d["nota"])}<i>★★★★★</i></strong><span>{int(d["avaliacoes"])} avaliações no Google ({mes}/{hoje.year})</span></li>')
elif demo:
    info.append('<li><strong>Sua nota</strong><span>as avaliações do seu Google</span></li>')
H = d.get("horarios") or {}
hhmm = lambda v: v[:2].lstrip("0") + "h" + (v[3:] if v[3:] != "00" else "")
linhas, faixas = "", {}
for chave, rotulo, dias in (("semana", "Segunda a sexta", "12345"), ("sabado", "Sábado", "6"), ("domingo", "Domingo", "0")):
    if chave not in H:
        continue
    v = H[chave]
    if v:
        if not all(re.fullmatch(r"\d\d:\d\d", x) for x in v):
            sys.exit("horários no formato 08:00")
        for k in dias:
            faixas[k] = v
    linhas += f'<tr data-d="{dias}"><td>{rotulo}</td><td>{hhmm(v[0])+" às "+hhmm(v[1]) if v else "Fechado"}</td></tr>'
if linhas:
    info.append('<li><strong id="agora">Horários</strong><span id="agora2">veja abaixo</span></li>')
else:
    linhas = "<tr><td>Horário de funcionamento</td><td>a confirmar</td></tr>"
if end or bairro:
    info.append(f'<li><strong>{e(end or bairro)}</strong><span>{e(bairro if end else cidade)}</span></li>')
elif demo:
    info.append('<li><strong>Seu endereço</strong><span>com botão de rota</span></li>')
onde = ", ".join(x for x in (end, bairro, cidade) if x)
rota = (f'<a class="btn preto" href="https://www.google.com/maps/search/?api=1&amp;query={quote_plus(onde)}" target="_blank" rel="noopener">Como chegar</a>' if end else "")

aviso = ("Modelo de demonstração feito por Lucas. Nome e dados fictícios, fotos ilustrativas." if demo
         else f"Prévia feita por Lucas para {e(completo)}. Não é o site oficial.")
rodape = "Modelo de demonstração com dados fictícios." if demo else f"Prévia não oficial, criada para avaliação de {e(completo)}."
recado = ("<b>Como fica o seu:</b> entram o nome, a logo, as cores, as fotos, os serviços e os horários do seu negócio." if demo else
          "<b>Recado para o dono (só na prévia):</b> usei informações e imagens publicadas por vocês no Google para mostrar como ficaria. Posso trocar fotos, cores, textos e serviços. Nada vai para um site oficial sem a aprovação de vocês.")
op = lambda n, v, c: f'<label class="op"><input type="radio" name="{n}" value="{e(v)}"{" checked" if c else ""}><span>{e(v)}</span></label>'
carros = "".join(op("carro", v, i == 0) for i, v in enumerate(["Hatch", "Sedã", "SUV", "Picape"]))
ops = "".join(op("serv", v, i == 0) for i, v in enumerate([s["nome"] for s in servicos] + ["Não sei ainda"]))
nav = '<li><a href="#servicos">Serviços</a></li>' + ('<li><a href="#resultados">Antes e depois</a></li>' if antes else "") + '<li><a href="#onde">Onde estamos</a></li>'
botao2 = ('<a class="btn linha" href="#resultados">Ver antes e depois</a>' if antes else '<a class="btn linha" href="#servicos">Ver serviços</a>')
frase = d.get("frase", "Seu carro em boas mãos")
descricao = d.get("descricao") or f"{sub} em {bairro + ', ' if bairro else ''}{cidade}."

JS = """
const form=document.getElementById('form'),st=document.getElementById('status');
document.querySelectorAll('[data-p]').forEach(a=>a.addEventListener('click',()=>{const i=[...form.serv].find(x=>x.value===a.dataset.p);if(i)i.checked=true}));
document.getElementById('enviar').addEventListener('click',()=>{st.textContent='No seu site, este botão abre o seu WhatsApp com a mensagem pronta.'});
const F=__FAIXAS__,ag=document.getElementById('agora');
const n=new Date(new Date().toLocaleString('en-US',{timeZone:'America/Sao_Paulo'})),dia=String(n.getDay()),t=('0'+n.getHours()).slice(-2)+':'+('0'+n.getMinutes()).slice(-2);
document.querySelectorAll('tr[data-d]').forEach(r=>{if(r.dataset.d.includes(dia))r.classList.add('hoje')});
if(ag){const f=F[dia],ab=f&&t>=f[0]&&t<f[1];ag.textContent=ab?'Aberto agora':'Fechado agora';document.getElementById('agora2').textContent=ab?'Fecha às '+f[1]:'Veja os horários abaixo'}
const barra=document.getElementById('barra'),vis=new Map();
const obs=new IntersectionObserver(es=>{es.forEach(x=>vis.set(x.target,x.isIntersecting));barra.style.display=[...vis.values()].some(Boolean)?'none':''});
['inicio','orcamento'].forEach(i=>obs.observe(document.getElementById(i)));
""".replace("__FAIXAS__", json.dumps(faixas))

html = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">
<title>{"Modelo de demonstração" if demo else "Prévia: " + e(completo)}</title>
<style>{fontes}{css}</style></head><body>
<div class="aviso">{aviso}</div>
<div class="topo"><nav class="w nav" aria-label="Principal"><a class="logo" href="#inicio">{marca}</a><ul>{nav}</ul><a class="btn" href="#orcamento">Orçamento</a></nav></div>
<header class="hero" id="inicio">{capa}<div class="w"><h1>{e(frase)}</h1><p>{e(descricao)}</p><div class="acoes"><a class="btn" href="#orcamento">Pedir orçamento no WhatsApp</a>{botao2}</div></div></header>
{'<div class="info"><ul class="w">' + "".join(info) + "</ul></div>" if info else ""}
<section class="w sec" id="servicos"><h2>Nossos serviços</h2><p class="sub">Escolha o que seu carro precisa.</p><div class="cards">{"".join(cards)}</div></section>
{antes}{equipe}
<section class="claro" id="orcamento"><div class="w sec"><div class="orc"><h2>Peça seu orçamento</h2><p class="sub">Escolha as opções e a mensagem já vai pronta.</p>
<form id="form" onsubmit="return false"><fieldset><legend>Seu carro</legend><div class="ops">{carros}</div></fieldset>
<fieldset><legend>Serviço</legend><div class="ops s">{ops}</div></fieldset>
<button class="btn" type="button" id="enviar">Enviar pelo WhatsApp</button><p class="status" id="status" role="status"></p></form></div></div></section>
<section class="w sec onde" id="onde"><div><h2>Onde estamos</h2><address>{e(onde) if end else ("Aqui entram o seu endereço e a sua cidade." if demo else e(cidade) + ", endereço a confirmar")}</address>{rota}</div><table aria-label="Horário de funcionamento">{linhas}</table></section>
<div class="w"><p class="dono">{recado}</p></div>
<footer><div class="w"><div class="logo">{marca}</div><p>{rodape}</p></div></footer>
<a class="btn barra" href="#orcamento" id="barra" style="display:none">Pedir orçamento</a>
<script>{JS}</script></body></html>"""
os.makedirs(a.saida, exist_ok=True)
saida = os.path.join(a.saida, slug + ".html")
open(saida, "w", encoding="utf-8").write(html)
print(saida)
