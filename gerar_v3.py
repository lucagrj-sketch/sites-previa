#!/usr/bin/env python3
"""Gera a prévia no modelo escuro (v3, o mesmo visual de lavabrisa-demo) a partir de um JSON.
Uso: python3 -I <clone>/gerar_v3.py dados.json --saida <pasta> [--substituir]
Sai <pasta>/<slug>/index.html (link: .../sites-previa/<slug>/).
Obrigatórios: slug, nome. Todo o resto é opcional; só use dados confirmados no Google do negócio.
  subtitulo   ex. "Lava-jato e estética automotiva"   frase / frase_destaque  título (a 2ª parte vai em cor)
  descricao   texto da abertura                       endereco, bairro, cidade
  nota "4,9", avaliacoes 150                          cor  destaque, ex. "#ff5a1f"
  whatsapp    só dígitos com DDD, ex. "32999998888" (o número público do negócio; sem ele, o botão abre o WhatsApp sem número)
  horarios    {"semana":["08:00","18:00"],"sabado":["08:00","14:00"],"domingo":null}
  capa        {"url","posicao":"50% 50%"}  foto do proprietário para o topo
  logo        recorte {"url","w","h","corte":[x0,x1,y0,y1]} (frações)
  servicos    [{"nome","descricao","foto","posicao"}]  sem preço
  fotos       [{"url","posicao"}] galeria (3 a 5 fotos do proprietário)
  diferenciais ["texto curto", ...] só o que o negócio mostra no Google (ex. "Leva e traz")
  instagram   usuário sem @
"""
import argparse, datetime, json, os, re, sys
from html import escape
from urllib.parse import quote, quote_plus

AQUI = os.path.dirname(os.path.abspath(__file__))
p = argparse.ArgumentParser(); p.add_argument("dados"); p.add_argument("--saida", required=True); p.add_argument("--substituir", action="store_true")
a = p.parse_args()
d = json.load(open(a.dados, encoding="utf-8"))
slug, nome = d.get("slug", ""), d.get("nome", "")
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug) or slug in ("index", "lavabrisa-demo") or not nome:
    sys.exit("slug (minúsculas e hífens) e nome são obrigatórios")
if os.path.exists(os.path.join(AQUI, slug)) and not a.substituir:
    sys.exit(f"{slug}/ já existe. Se for o mesmo negócio, use --substituir; se não, outro slug.")
e = lambda v: escape(str(v), quote=True)
def url(u):
    u = str(u)
    if not u.startswith("https://") or any(c in u for c in " \"'<>()"):
        sys.exit("URL de foto inválida: " + u)
    return e(u)
pos = lambda v: v if re.fullmatch(r"\d{1,3}% \d{1,3}%", str(v or "")) else "50% 50%"
def recorte(r, alt):
    x0, x1, y0, y1 = map(float, r["corte"]); w, h = x1 - x0, y1 - y0
    return (f'<span class="rec" style="aspect-ratio:{w*float(r["w"])/(h*float(r["h"])):.4f}"><img src="{url(r["url"])}" alt="{e(alt)}" '
            f'style="width:{100/w:.3f}%;left:{-x0/w*100:.3f}%;top:{-y0/h*100:.3f}%"></span>')

css = open(os.path.join(AQUI, "estilo-v3.css"), encoding="utf-8").read()
cor = d.get("cor", "")
if re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
    r_, g_, b_ = (int(cor[i:i+2], 16) for i in (1, 3, 5))
    lum = 0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_
    css += f":root{{--ac:{cor};--ac2:{cor};--acink:{'#0a0a0b' if lum > 110 else '#ffffff'}}}.btn--ac:hover{{filter:brightness(1.1)}}"

sub = d.get("subtitulo", "Lava-jato e estética automotiva")
cidade, bairro, end = d.get("cidade", "Juiz de Fora (MG)"), d.get("bairro", ""), d.get("endereco", "")
onde = ", ".join(x for x in (end, bairro, cidade) if x)
zap = re.sub(r"\D", "", str(d.get("whatsapp", "")))
def wa(txt):
    base = f"https://wa.me/55{zap}" if len(zap) in (10, 11) else "https://wa.me/"
    return e(f"{base}?text={quote(txt)}")
ola = f"Olá, {nome}! Vi o site e quero agendar."
ICON = {
 "wa": '<path fill="currentColor" d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01A9.84 9.84 0 0 0 12.04 2Zm0 18.15h-.01a8.2 8.2 0 0 1-4.19-1.15l-.3-.18-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 2.2 0 4.27.86 5.83 2.42a8.18 8.18 0 0 1 2.41 5.83c0 4.54-3.7 8.23-8.24 8.23Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.16.25-.64.81-.79.97-.14.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23-1.47-1.38-1.72-.14-.25-.02-.38.11-.51.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.13-.56-1.35-.76-1.84-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.43.06-.66.31-.22.25-.86.85-.86 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.23 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.28Z"/>',
 "ok": '<path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="m5 12.5 4.5 4.5L19 7.5"/>',
 "drop": '<path fill="currentColor" d="M12 2.5c-.3 0-.6.15-.78.4C9.6 5.2 5 11.3 5 15a7 7 0 0 0 14 0c0-3.7-4.6-9.8-6.22-12.1A.95.95 0 0 0 12 2.5Z"/>'}
simbolos = "".join(f'<symbol id="{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICON.items())
ic = lambda k: f'<svg aria-hidden="true"><use href="#{k}"/></svg>'
btn_wa = lambda txt, rot, cls="btn btn--ac": f'<a class="{cls}" href="{wa(txt)}" target="_blank" rel="noopener">{ic("wa")}{rot}</a>'

marca = recorte(d["logo"], "Logo " + nome) if d.get("logo") else f'<svg aria-hidden="true" style="color:var(--ac)"><use href="#drop"/></svg><span translate="no">{e(nome)}</span>'

# topo
frase = d.get("frase") or f"{sub} {('no ' + bairro) if bairro else 'em ' + cidade.split(' (')[0]}."
fd = d.get("frase_destaque", "")
h1 = e(frase) + (f" <em>{e(fd)}</em>" if fd else "")
descricao = d.get("descricao") or f"{sub} em {cidade}. Agende pelo WhatsApp e receba valor e horário na hora."
H = d.get("horarios") or {}
chips = []
if d.get("nota") and d.get("avaliacoes"):
    chips.append(f'<li class="nota"><b>★★★★★</b>{e(d["nota"])} no Google · {int(d["avaliacoes"])} avaliações</li>')
if H.get("semana"):
    chips.append(f'<li>{ic("ok")}{"Seg a sáb" if H.get("sabado") else "Seg a sex"}</li>')
for t in (d.get("diferenciais") or [])[:2]:
    chips.append(f'<li>{ic("ok")}{e(t)}</li>')
if d.get("capa"):
    c = d["capa"]
    pic = f'<figure class="hero__pic"><img src="{url(c["url"])}" alt="{e(nome)}" style="object-position:{pos(c.get("posicao"))}" fetchpriority="high"></figure>'
else:
    pic = f'<figure class="hero__pic vazio" aria-hidden="true"><svg viewBox="0 0 24 24">{ICON["drop"]}</svg></figure>'

servicos = d.get("servicos") or []
faixa = ""
if servicos:
    itens = "".join(f"<span>{e(s['nome'])}</span>" for s in servicos) * (2 if len(servicos) > 3 else 4)
    faixa = f'<div class="strip" aria-hidden="true"><div class="strip__in">{itens}{itens}</div></div>'
cards = ""
for i, s in enumerate(servicos, 1):
    foto = f'<div class="foto"><img src="{url(s["foto"])}" alt="{e(s["nome"])}" loading="lazy" style="object-position:{pos(s.get("posicao"))}"></div>' if s.get("foto") else ""
    num = "" if foto else f'<p class="n">{i:02d}</p>'
    cards += (f'<article>{foto}{num}<h3>{e(s["nome"])}</h3><p>{e(s.get("descricao",""))}</p>'
              f'<div class="row"><a class="more" href="{wa("Quero saber valor e horário de: " + s["nome"])}" target="_blank" rel="noopener">Pedir valor e horário <span>→</span></a></div></article>')
sec_serv = ""
if cards:
    sec_serv = f'''<section class="sec alt" id="servicos" aria-labelledby="svc-h"><div class="w">
<div class="head"><p class="eyebrow">Serviços</p><h2 id="svc-h">O que a {e(nome)} faz pelo seu carro.</h2>
<p class="lead">Mande uma foto do carro no WhatsApp e receba o valor e o horário antes de levar.</p></div>
<div class="svc">{cards}</div>
<div class="band"><p><b>Cada carro chega de um jeito.</b> O valor sai na hora, pelo WhatsApp, sem compromisso.</p>{btn_wa("Olá! Quero um orçamento. Vou mandar a foto do carro.", "Pedir orçamento")}</div>
</div></section>'''

fotos = d.get("fotos") or []
gal = ""
if len(fotos) >= 3:
    figs = "".join(f'<figure><img src="{url(f["url"])}" alt="Foto de {e(nome)}" loading="lazy" style="object-position:{pos(f.get("posicao"))}"></figure>' for f in fotos[:5])
    gal = f'''<section class="sec" aria-labelledby="gal-h"><div class="w"><div class="head"><p class="eyebrow">Trabalhos</p>
<h2 id="gal-h">Fotos da {e(nome)}.</h2></div><div class="gal">{figs}</div></div></section>'''

difs = d.get("diferenciais") or []
sec_dif = ""
if len(difs) >= 3:
    li = "".join(f'<div>{ic("ok")}{e(t)}</div>' for t in difs[:8])
    sec_dif = f'''<section class="sec" aria-labelledby="why-h"><div class="w why"><div><p class="eyebrow">Por que a {e(nome)}</p>
<h2 id="why-h">Motivos para <em>agendar aqui.</em></h2></div><div class="why__grid">{li}</div></div></section>'''

passos = '''<section class="sec alt" id="como" aria-labelledby="como-h"><div class="w"><div class="head"><p class="eyebrow">Como agendar</p>
<h2 id="como-h">Do WhatsApp ao carro pronto.</h2></div><div class="steps" style="grid-template-columns:1fr"><ol>
<li><h3>Mande uma mensagem</h3><p>Diga o modelo do carro e o serviço que você quer. Se puder, mande uma foto.</p></li>
<li><h3>Combine valor e horário</h3><p>Você recebe o valor e escolhe o dia que fica melhor.</p></li>
<li><h3>Leve o carro</h3><p>É só chegar no horário marcado.</p></li>
<li><h3>Retire pronto</h3><p>Você confere o resultado na hora de buscar.</p></li></ol></div></div></section>'''

dias = (("semana", "Seg a sex", "12345"), ("sabado", "Sábado", "6"), ("domingo", "Domingo", "0"))
hh = lambda v: v[:2].lstrip("0") + "h" + (v[3:] if v[3:] != "00" else "")
horas = ""
for k, rot, ds in dias:
    if k in H:
        v = H[k]
        if v and not all(re.fullmatch(r"\d\d:\d\d", x) for x in v):
            sys.exit("horários no formato 08:00")
        horas += f'<span data-d="{ds}">{rot}</span><span data-d="{ds}">{hh(v[0]) + " às " + hh(v[1]) if v else "fechado"}</span>'
mapa_q = quote_plus(f"{nome}, {onde}")
insta = f'<div><dt>Instagram</dt><dd><a href="https://instagram.com/{e(d["instagram"])}" target="_blank" rel="noopener">@{e(d["instagram"])}</a></dd></div>' if d.get("instagram") else ""
sec_onde = f'''<section class="sec" id="onde" aria-labelledby="onde-h"><div class="w"><div class="head"><p class="eyebrow">Onde estamos</p>
<h2 id="onde-h">{e(("No " + bairro) if bairro else "Em " + cidade.split(" (")[0])}.</h2></div>
<div class="where"><div class="where__card"><dl>
<div><dt>Endereço</dt><dd>{e(end) + "<br>" if end else ""}{e(", ".join(x for x in (bairro, cidade) if x))}</dd></div>
{'<div><dt>Horário</dt><dd><div class="hours">' + horas + '</div></dd></div>' if horas else ""}{insta}
</dl><div class="ctas">{btn_wa(ola, "Agendar")}<a class="btn btn--ghost" href="https://www.google.com/maps/search/?api=1&amp;query={mapa_q}" target="_blank" rel="noopener">Como chegar</a></div></div>
<div class="map"><iframe title="Mapa: {e(nome)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={mapa_q}&amp;output=embed"></iframe></div></div>
<p class="dono"><b>Recado para o dono (só nesta prévia):</b> montei esta página com as informações e as fotos que vocês publicaram no Google, para mostrar como ficaria o site de vocês. Dá para trocar fotos, cores, textos e serviços. Nada vira site oficial sem a aprovação de vocês.</p>
</div></section>'''

fundo = f'<img src="{url(d["capa"]["url"])}" alt="" loading="lazy" style="object-position:{pos(d["capa"].get("posicao"))}">' if d.get("capa") else ""
final = f'''<section class="final" aria-labelledby="final-h">{fundo}<div class="w"><p class="eyebrow" style="justify-content:center">{e(nome)}</p>
<h2 id="final-h">Agende pelo <em>WhatsApp.</em></h2><p class="lead">Mande o modelo do carro e o serviço. A resposta vem com valor e horário.</p>
<div class="ctas">{btn_wa(ola, "Agendar no WhatsApp")}</div></div></section>'''

nav = "".join(f'<a href="#{i}">{t}</a>' for i, t in (("servicos", "Serviços"), ("como", "Como agendar"), ("onde", "Onde estamos")) if i != "servicos" or cards)
JS = """{const fab=document.querySelector('.fab'),h=document.querySelector('.hero .ctas');
if(fab&&h&&'IntersectionObserver' in window){new IntersectionObserver(es=>{for(const x of es)fab.classList.toggle('on',!x.isIntersecting&&x.boundingClientRect.top<0)}).observe(h)}else if(fab)fab.classList.add('on');
const n=new Date(new Date().toLocaleString('en-US',{timeZone:'America/Sao_Paulo'})),dia=String(n.getDay());
document.querySelectorAll('.hours [data-d]').forEach(s=>{if(s.dataset.d.includes(dia))s.classList.add('hoje')})}"""

html = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#0a0a0b">
<title>Prévia: {e(nome)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,600;0,700;0,800;1,800&family=Barlow:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">{simbolos}</svg>
<div class="aviso">Prévia feita por Lucas para {e(nome)}. Não é o site oficial.</div>
<header class="top"><div class="w"><a class="logo" href="#top" aria-label="{e(nome)}, início">{marca}</a><nav aria-label="Principal">{nav}</nav>{btn_wa(ola, '<span class="lbl">Agendar no WhatsApp</span>')}</div></header>
<main id="top">
<section class="hero" aria-labelledby="h1"><div class="w"><div class="hero__txt">
<p class="eyebrow">{e(" · ".join(x for x in (bairro, cidade.split(" (")[0]) if x))}</p>
<h1 id="h1">{h1}</h1><p class="lead">{e(descricao)}</p>
<div class="ctas">{btn_wa(ola, "Agendar no WhatsApp")}{'<a class="btn btn--ghost" href="#servicos">Ver serviços</a>' if cards else ""}</div>
{'<ul class="chips">' + "".join(chips) + "</ul>" if chips else ""}</div>{pic}</div></section>
{faixa}{sec_serv}{sec_dif}{gal}{passos}{sec_onde}{final}
</main>
<footer class="foot"><div class="w"><a class="logo" href="#top">{marca}</a><nav aria-label="Rodapé">{nav}</nav>
<div class="note"><span>Prévia não oficial, criada para avaliação de {e(nome)}.</span><span>Fotos e informações do perfil público no Google.</span></div></div></footer>
<a class="fab" href="{wa(ola)}" target="_blank" rel="noopener" aria-label="Agendar no WhatsApp">{ic("wa")}</a>
<script>{JS}</script></body></html>"""
out = os.path.join(a.saida, slug)
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
print(os.path.join(out, "index.html"))
