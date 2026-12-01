#!/usr/bin/env python3
"""Gera o horoscopo do dia dos 12 signos e salva em dados/horoscopo.json.

Os textos sao proprios (escritos para este painel), sem copiar nenhum site,
entao nao ha problema de direitos autorais. Para cada dia, o robo sorteia
frases diferentes para cada signo. O sorteio depende so da data, entao rodar
o robo varias vezes no mesmo dia gera sempre o mesmo resultado.

Gera hoje e os proximos 2 dias: se o robo atrasar, a TV ja tem o dia seguinte.
So usa a biblioteca padrao do Python.
"""
import hashlib
import json
import os
import random
from datetime import datetime, timedelta, timezone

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

GERAL = [
    "O dia favorece conversas sinceras e novos acordos.",
    "Boas notícias podem chegar de quem você menos espera.",
    "Sua energia está em alta: aproveite para tirar planos do papel.",
    "É um bom momento para organizar a casa e as finanças.",
    "A intuição estará afiada hoje, confie no que sente.",
    "Pessoas próximas vão valorizar a sua ajuda.",
    "Um convite inesperado pode animar o seu dia.",
    "O trabalho em equipe traz ótimos resultados hoje.",
    "Dia de colher os frutos de um esforço antigo.",
    "Mudanças pequenas na rotina trarão mais leveza.",
    "Sua criatividade chama a atenção de quem está à sua volta.",
    "Um assunto pendente finalmente se resolve.",
    "O clima é de reencontros e boas lembranças.",
    "Você terá facilidade para aprender algo novo.",
    "A paciência será sua maior aliada nesta jornada.",
    "Bom dia para cuidar de si e recarregar as energias.",
    "Novas oportunidades surgem no trabalho.",
    "A sorte sorri para quem tem coragem de começar.",
    "Uma conversa franca vai esclarecer dúvidas.",
    "O dia pede foco: termine o que começou.",
    "A família estará no centro das atenções.",
    "Seu bom humor vai contagiar quem estiver por perto.",
    "Ideias guardadas há tempo ganham força agora.",
    "É hora de acreditar mais no seu potencial.",
    "Amizades verdadeiras se fortalecem hoje.",
    "Você vai encontrar a solução que procurava.",
    "O dia traz equilíbrio entre trabalho e lazer.",
    "Um gesto de carinho fará toda a diferença.",
    "Planejar com calma trará segurança para as decisões.",
    "Boas energias cercam os seus projetos pessoais.",
]

AMOR = [
    "No amor, demonstre o que sente sem medo.",
    "No amor, o diálogo aproxima e acalma o coração.",
    "No amor, um encontro especial pode acontecer.",
    "No amor, pequenas surpresas renovam a relação.",
    "No amor, a cumplicidade estará em alta.",
    "No amor, ouça mais e julgue menos.",
    "No amor, um olhar pode dizer mais que palavras.",
    "No amor, aproveite bons momentos a dois.",
    "No amor, deixe o passado para trás e siga em frente.",
    "No amor, o carinho do dia a dia faz a diferença.",
    "No amor, a sinceridade fortalece os laços.",
    "No amor, alguém do seu convívio pode se aproximar.",
    "No amor, a leveza será o melhor caminho.",
    "No amor, planeje um programa diferente.",
    "No amor, valorize quem está sempre ao seu lado.",
]

CONSELHO = [
    "Dica: sorria mais, isso abre portas.",
    "Dica: evite gastos por impulso.",
    "Dica: beba bastante água e descanse bem.",
    "Dica: anote suas ideias para não esquecer.",
    "Dica: diga sim às novas experiências.",
    "Dica: respire fundo antes de responder.",
    "Dica: ligue para alguém de quem sente falta.",
    "Dica: reserve um tempo só para você.",
    "Dica: agradeça pelas pequenas conquistas.",
    "Dica: mantenha o foco nas prioridades.",
    "Dica: confie no seu próprio ritmo.",
    "Dica: uma caminhada vai clarear a mente.",
    "Dica: organize a agenda logo cedo.",
    "Dica: seja gentil, a gentileza volta.",
    "Dica: não deixe para amanhã o que pode fazer hoje.",
]

CORES = [
    "Azul", "Verde", "Amarelo", "Branco", "Vermelho", "Laranja",
    "Rosa", "Lilás", "Dourado", "Prata", "Turquesa", "Vinho",
]


def sorteador(data, extra=""):
    semente = hashlib.sha256(f"horoscopo-{data.isoformat()}-{extra}".encode()).hexdigest()
    return random.Random(int(semente, 16))


def gerar_dia(data):
    sorte = sorteador(data)
    # Cada signo recebe frases diferentes dos outros no mesmo dia
    geral = sorte.sample(GERAL, len(SIGNOS))
    amor = sorte.sample(AMOR, len(SIGNOS)) if len(AMOR) >= len(SIGNOS) else [sorte.choice(AMOR) for _ in SIGNOS]
    conselho = sorte.sample(CONSELHO, len(SIGNOS))
    cores = sorte.sample(CORES, len(SIGNOS))
    signos = []
    for i, (cod, nome, periodo) in enumerate(SIGNOS):
        signos.append({
            "id": cod,
            "nome": nome,
            "periodo": periodo,
            "texto": f"{geral[i]} {amor[i]}",
            "dica": conselho[i],
            "numero": sorteador(data, cod).randint(1, 60),
            "cor": cores[i],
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
