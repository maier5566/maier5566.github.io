#!/usr/bin/env python3
"""Busca os resultados em ojogodobicho.com/deu_no_poste.htm e salva em dados/resultados.json.

So usa a biblioteca padrao do Python. Se a busca falhar ou nao achar nenhuma
tabela de resultados, o arquivo antigo NAO e alterado (a TV continua mostrando
o ultimo resultado salvo).
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser

URL = "https://www.ojogodobicho.com/deu_no_poste.htm"
SAIDA = os.path.join(os.path.dirname(__file__), "..", "dados", "resultados.json")
PAGINA = os.path.join(os.path.dirname(__file__), "..", "index.html")
MARCA = re.compile(r"/\*DADOS_INICIO\*/.*?/\*DADOS_FIM\*/", re.S)


def embutir(dados):
    """Coloca o resultado dentro do index.html, para a TV mostrar na hora, sem esperar outra busca."""
    try:
        with open(PAGINA, encoding="utf-8") as f:
            html = f.read()
    except OSError:
        return
    js = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    novo = MARCA.sub(lambda _: "/*DADOS_INICIO*/var EMBUTIDO=" + js + ";/*DADOS_FIM*/", html, count=1)
    if novo != html:
        with open(PAGINA, "w", encoding="utf-8") as f:
            f.write(novo)
MAX_TABELAS = 6
NUMERO = re.compile(r"^\d{3,4}(-\d{1,2})?$")


class LeitorTabelas(HTMLParser):
    """Junta todas as tabelas da pagina (texto das celulas) e o titulo antes de cada uma."""

    TITULOS = {"h1", "h2", "h3", "h4", "h5", "caption", "strong", "b", "p", "div", "span"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tabelas = []
        self.pilha = []          # tabelas abertas (suporta tabela dentro de tabela)
        self.celula = None
        self.ultimo_texto = ""
        self.ignorar = 0         # dentro de <script>/<style>

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.ignorar += 1
        elif tag == "table":
            self.pilha.append({"titulo": self.ultimo_texto, "linhas": [], "linha": None, "legenda": ""})
        elif tag == "tr" and self.pilha:
            self.pilha[-1]["linha"] = []
        elif tag in ("td", "th") and self.pilha:
            self.celula = []
        elif tag == "br" and self.celula is not None:
            self.celula.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.ignorar = max(0, self.ignorar - 1)
        elif tag in ("td", "th") and self.pilha and self.celula is not None:
            texto = " ".join("".join(self.celula).split())
            t = self.pilha[-1]
            if t["linha"] is None:
                t["linha"] = []
            t["linha"].append(texto)
            self.celula = None
        elif tag == "tr" and self.pilha:
            t = self.pilha[-1]
            if t["linha"] and any(c for c in t["linha"]):
                t["linhas"].append(t["linha"])
            t["linha"] = None
        elif tag == "table" and self.pilha:
            self.tabelas.append(self.pilha.pop())

    def handle_data(self, data):
        if self.ignorar:
            return
        if self.celula is not None:
            self.celula.append(data)
            return
        texto = " ".join(data.split())
        if len(texto) >= 4:
            if self.pilha:
                self.pilha[-1]["legenda"] = texto
            else:
                self.ultimo_texto = texto[:120]


POSICAO = re.compile(r"^\d{1,2}\s*[º°o]?$")


def e_tabela_de_resultado(linhas):
    """Tabela do dia = linhas comecando com a posicao (1, 2, ... 7) e pelo menos
    3 linhas com numeros de 3/4 digitos. Assim a tabela de "arquivo" (que comeca
    com datas) nao entra no lugar do resultado do dia, nem num domingo nem de manha
    cedo, quando ainda nao saiu nenhuma extracao."""
    com_numero = [l for l in linhas if l and POSICAO.match(l[0])
                  and any(NUMERO.match(c) for c in l[1:])]
    return len(com_numero) >= 3


def baixar():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        bruto = r.read()
        charset = r.headers.get_content_charset()
    for cod in filter(None, [charset, "utf-8", "iso-8859-1"]):
        try:
            return bruto.decode(cod)
        except (UnicodeDecodeError, LookupError):
            continue
    return bruto.decode("utf-8", "replace")


def extrair(html):
    leitor = LeitorTabelas()
    leitor.feed(html)
    resultado = []
    vistos = set()
    for t in leitor.tabelas:
        linhas = t["linhas"]
        if not e_tabela_de_resultado(linhas):
            continue
        chave = json.dumps(linhas)
        if chave in vistos:
            continue
        vistos.add(chave)
        # primeira linha sem numeros = cabecalho
        cabecalho = []
        if linhas and not any(NUMERO.match(c) for c in linhas[0]):
            cabecalho, linhas = linhas[0], linhas[1:]
        resultado.append({"titulo": t["titulo"], "cabecalho": cabecalho, "linhas": linhas})
        if len(resultado) >= MAX_TABELAS:
            break
    return resultado


def main():
    if len(sys.argv) > 1:                      # teste local: python buscar_resultados.py arquivo.htm
        with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
            html = f.read()
    else:
        try:
            html = baixar()
        except Exception as e:
            print(f"Falha ao baixar a pagina: {e}. Mantendo os dados antigos.")
            return 0
    tabelas = extrair(html)
    if not tabelas:
        print("Nenhuma tabela de resultados encontrada. Mantendo os dados antigos.")
        return 0

    antigo = {}
    try:
        with open(SAIDA, encoding="utf-8") as f:
            antigo = json.load(f)
    except Exception:
        pass
    if antigo.get("tabelas") == tabelas:
        print("Resultados iguais aos ja salvos. Nada a fazer.")
        embutir(antigo)   # garante que a pagina tambem tem o ultimo resultado
        return 0

    agora = datetime.now(timezone(timedelta(hours=-3)))   # horario de Brasilia
    dados = {
        "fonte": URL,
        "atualizado_em": agora.strftime("%Y-%m-%dT%H:%M:%S-03:00"),
        "tabelas": tabelas,
    }
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    embutir(dados)
    print(f"Salvo: {len(tabelas)} tabela(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
