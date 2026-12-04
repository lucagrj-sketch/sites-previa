"""Gera a prévia de um negócio a partir de modelo-previa.txt.
Uso: python3 gerar_previa.py --slug nome-do-negocio --nome "Nome" [--linha2 "Lava Jato"]
     --nota 4,9 --avaliacoes 150 [--endereco "Rua X, 10"] [--saida pasta]
Só informe dados confirmados. Não copie fotos nem avaliações."""
import argparse, datetime, html, pathlib, re, sys
p = argparse.ArgumentParser()
p.add_argument('--slug', required=True)
p.add_argument('--nome', required=True)
p.add_argument('--linha2', default='')
p.add_argument('--nota', required=True)
p.add_argument('--avaliacoes', required=True, type=int)
p.add_argument('--endereco', default='')
p.add_argument('--saida', default='.')
a = p.parse_args()
if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a.slug) or a.slug == 'index':
    sys.exit('slug inválido: use minúsculas, números e hífen')
nome = html.escape(a.nome)
meses = 'jan fev mar abr mai jun jul ago set out nov dez'.split()
hoje = datetime.date.today()
campos = dict(
    TITULO=f'Prévia: {nome}',
    NOME=nome + (f'<br>{html.escape(a.linha2)}' if a.linha2 else ''),
    AVISO=f'Prévia feita por Lucas para {nome}. Não é o site oficial.',
    NOTA=f'{html.escape(a.nota)} <span>★★★★★</span>',
    NOTA_TXT=f'{a.avaliacoes} avaliações no Google ({meses[hoje.month-1]}/{hoje.year})',
    SUB_SERVICOS='Pacotes sugeridos. Vocês confirmam os serviços, itens e valores.',
    ENDERECO=(html.escape(a.endereco) if a.endereco else 'Endereço a confirmar') + '<br>Juiz de Fora (MG)',
    HORARIOS='<table aria-label="Horário"><tr><td>Horário de funcionamento</td><td>a confirmar</td></tr></table>',
    RODAPE=f'Prévia não oficial, criada para avaliação de {nome}.')
t = (pathlib.Path(__file__).parent / 'modelo-previa.txt').read_text(encoding='utf-8')
for k, v in campos.items():
    t = t.replace(f'%%{k}%%', v)
if re.search(r'%%[A-Z_]+%%', t) or 'noindex' not in t:
    sys.exit('modelo incompleto')
saida = pathlib.Path(a.saida) / f'{a.slug}.html'
saida.write_text(t, encoding='utf-8')
print(saida)
