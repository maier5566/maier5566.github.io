#!/usr/bin/env python3
"""Gera o horoscopo do dia dos 12 signos e salva em dados/horoscopo.json.

Os textos sao proprios (scripts/frases_horoscopo.py), sem copiar nenhum site,
entao nao ha problema de direitos autorais. Cada dia usa as proximas frases
de cada lista, entao uma frase so se repete depois de ~2 semanas. Depende so
da data: rodar o robo varias vezes no mesmo dia gera sempre o mesmo resultado.

Gera hoje e os proximos 2 dias: se o robo atrasar, a TV ja tem o dia seguinte.
So usa a biblioteca padrao do Python.
"""
import hashlib
import json
import os
import random
from datetime import date, datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    FUSO = ZoneInfo("America/Sao_Paulo")
except Exception:  # sem base de fusos: Brasilia e UTC-3
    FUSO = timezone(timedelta(hours=-3))

SAIDA = os.path.join(os.path.dirname(__file__), "..", "dados", "horoscopo.json")
DIAS_GERADOS = 3

SIGNOS = [
    ("aries", "Áries", "21/03 a 19/04"),
    ("touro", "Touro", "20/04 a 20/05"),
    ("gemeos", "Gêmeos", "21/05 a 20/06"),
    ("cancer", "Câncer", "21/06 a 22/07"),
    ("leao", "Leão", "23/07 a 22/08"),
    ("virgem", "Virgem", "23/08 a 22/09"),
    ("libra", "Libra", "23/09 a 22/10"),
    ("escorpiao", "Escorpião", "23/10 a 21/11"),
    ("sagitario", "Sagitário", "22/11 a 21/12"),
    ("capricornio", "Capricórnio", "22/12 a 19/01"),
    ("aquario", "Aquário", "20/01 a 18/02"),
    ("peixes", "Peixes", "19/02 a 20/03"),
]

from frases_horoscopo import AMOR, CORES, DICA, GERAL, TRABALHO

INICIO = date(2026, 1, 1)

BICHOS = [
    "Avestruz", "Águia", "Burro", "Borboleta", "Cachorro", "Cabra", "Carneiro",
    "Camelo", "Cobra", "Coelho", "Cavalo", "Elefante", "Galo", "Gato", "Jacaré",
    "Leão", "Macaco", "Porco", "Pavão", "Peru", "Touro", "Tigre", "Urso",
    "Veado", "Vaca",
]


def dezenas(grupo):
    """Grupo 1 = 01-02-03-04 ... grupo 25 = 97-98-99-00."""
    return [f"{(grupo - 1) * 4 + k:02d}"[-2:] if (grupo - 1) * 4 + k < 100 else "00" for k in range(1, 5)]


def embaralhada(lista, nome):
    """Ordem fixa (sempre a mesma) e misturada de uma lista de frases."""
    copia = list(lista)
    random.Random("ordem-" + nome).shuffle(copia)
    return copia


ORDEM = {nome: embaralhada(lista, nome) for nome, lista in
         (("geral", GERAL), ("amor", AMOR), ("trabalho", TRABALHO), ("dica", DICA))}


def frases_do_dia(nome, vez):
    """As 12 frases da 'vez' (dia) numa lista que vai andando sem pular nenhuma.

    Cada dia usa as 12 frases seguintes da lista; uma frase so volta
    depois que a lista inteira foi usada.
    """
    lista = ORDEM[nome]
    return [lista[(vez * len(SIGNOS) + i) % len(lista)] for i in range(len(SIGNOS))]


def sorteador(data, extra=""):
    semente = hashlib.sha256(f"horoscopo-{data.isoformat()}-{extra}".encode()).hexdigest()
    return random.Random(int(semente, 16))


def gerar_dia(data):
    n = (data - INICIO).days
    sorte = sorteador(data)
    geral = frases_do_dia("geral", n)
    # Dias pares falam de amor, dias impares de trabalho e dinheiro
    segunda = frases_do_dia("amor" if n % 2 == 0 else "trabalho", n // 2)
    dica = frases_do_dia("dica", n)
    cores = sorte.sample(CORES, len(SIGNOS))
    # Bicho do dia: cada signo recebe um bicho diferente
    grupos = sorte.sample(range(1, 26), len(SIGNOS))
    signos = []
    for i, (cod, nome, periodo) in enumerate(SIGNOS):
        signos.append({
            "id": cod,
            "nome": nome,
            "periodo": periodo,
            "texto": f"{geral[i]} {segunda[i]}",
            "dica": dica[i],
            "numero": sorteador(data, cod).randint(1, 60),
            "cor": cores[i],
            "bicho": {"grupo": grupos[i], "nome": BICHOS[grupos[i] - 1], "dezenas": dezenas(grupos[i])},
        })
    return {"data": data.isoformat(), "signos": signos}


def main():
    agora = datetime.now(FUSO)
    hoje = agora.date()
    dados = {
        "atualizado_em": agora.isoformat(timespec="minutes"),
        "dias": [gerar_dia(hoje + timedelta(days=n)) for n in range(DIAS_GERADOS)],
    }
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    print(f"Horoscopo gerado para {hoje} e mais {DIAS_GERADOS - 1} dias.")


if __name__ == "__main__":
    main()
