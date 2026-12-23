#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later (usa o Piper, que é GPL)
"""Gera a narração e o tempo de cada palavra, de graça, na sua máquina.

Usa o Piper com a voz Faber em português do Brasil. Nenhuma conta, nenhuma
chave, nenhuma cota, e funciona sem internet depois que o modelo baixou.

O tempo de cada palavra não é estimado: o próprio Piper informa quantas
amostras de áudio cada som ocupou, e os espaços entre os sons marcam onde
uma palavra acaba e a outra começa.

    gerar-voz.py PASTA "O texto. Com ponto no fim de cada frase." [--alvo 34.3]

Com --alvo, as pausas entre as frases são esticadas ou encolhidas até a
narração terminar exatamente naquele segundo.

Com --prende, você fixa uma palavra num segundo exato:

    --prende cortou=21.0 --prende voltou=24.7

As pausas antes dela são ajustadas até ela cair ali. É assim que a narração
casa com uma animação que já tem os tempos fechados, sem mexer na animação.

Se a palavra se repete no texto, vale a primeira.

Escreve PASTA/voice.mp3, PASTA/voice.wav e PASTA/words.json
"""

import argparse
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

CASA = Path(__file__).resolve().parent.parent
MODELO = CASA / "voz" / "pt_BR-faber-medium.onnx"

MARCAS = ("^", "$", " ")     # inicio de frase, fim de frase, espaco
PAUSA_MIN = 0.16             # o menor respiro entre duas frases
PONTO = re.compile(r"(?<=[.!?])\s+")
LIMPA = re.compile(r"[^\wÀ-ÿ'-]+")


def _frases(texto):
    return [f.strip() for f in PONTO.split(texto.strip()) if f.strip()]


def _uma(voz, frase):
    """Devolve (audio, [(inicio, fim) de cada palavra]) daquela frase."""
    pedacos, sons = [], []
    for c in voz.synthesize(frase, include_alignments=True):
        pedacos.append(c.audio_float_array if hasattr(c, "audio_float_array") else c.audio_int16_array)
        if getattr(c, "phoneme_alignments", None):
            sons.extend(c.phoneme_alignments)
    audio = np.concatenate(pedacos) if pedacos else np.zeros(0)
    taxa = voz.config.sample_rate

    palavras, relogio, inicio, falando = [], 0.0, 0.0, False
    for som in sons:
        dur = int(som.num_samples) / taxa
        if som.phoneme in MARCAS:
            if falando:
                palavras.append((inicio, relogio))
                falando = False
            inicio = relogio + dur
        elif not falando:
            inicio, falando = relogio, True
        relogio += dur
    if falando:
        palavras.append((inicio, relogio))
    return audio, palavras, len(audio) / taxa



def _pausas(partes, presos, alvo):
    """Decide quanto silêncio vai entre cada par de frases.

    `presos` são os pontos fixos: (frase, segundo em que a fala começa dentro
    dela, segundo em que ela tem que cair no vídeo). Entre dois pontos fixos o
    silêncio é dividido por igual. Devolve uma pausa por vão."""
    vãos = max(0, len(partes) - 1)
    if not vãos:
        return []
    pausas = [PAUSA_MIN] * vãos
    antes, gasto = 0, 0.0
    somas = []
    acc = 0.0
    for a, _, d in partes:
        somas.append(acc)
        acc += d

    for frase, dentro, quando in sorted(presos):
        if frase == 0:
            continue
        preciso = quando - (somas[frase] + dentro)
        abertos = frase - antes
        se_tem = preciso - gasto
        if abertos > 0:
            cada = max(PAUSA_MIN, se_tem / abertos)
            for j in range(antes, frase):
                pausas[j] = cada
            gasto += cada * abertos
        antes = frase

    if alvo and antes < vãos:
        sobra = alvo - (acc + gasto)
        restantes = vãos - antes
        cada = max(PAUSA_MIN, sobra / restantes)
        for j in range(antes, vãos):
            pausas[j] = cada
    return pausas


def gerar(pasta, texto, alvo=None, mostra=None, prende=None, modelo=MODELO):
    from piper_tts import PiperVoice

    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    voz = PiperVoice.load(str(modelo), include_alignments=True)
    taxa = voz.config.sample_rate

    partes = []
    for frase in _frases(texto):
        audio, palavras, dur = _uma(voz, frase)
        if not palavras:
            raise RuntimeError(
                "O Piper não devolveu os tempos. Rode o instalador de novo."
            )
        partes.append((audio, palavras, dur))

    # onde cada palavra presa mora: em que frase, e a que altura dela
    presos = []
    for palavra, quando in (prende or {}).items():
        alvo_limpo = LIMPA.sub("", palavra).lower()
        achou = False
        for i, (_, palavras, _) in enumerate(partes):
            nomes = [LIMPA.sub("", w).lower() for w in _frases(texto)[i].split()]
            if alvo_limpo in nomes:
                presos.append((i, palavras[nomes.index(alvo_limpo)][0], quando))
                achou = True
                break
        if not achou:
            raise ValueError(f'A palavra "{palavra}" não está no texto.')

    pausas = _pausas(partes, presos, alvo)

    trilha, tempos, desloc = [], [], 0.0
    for i, (audio, palavras, dur) in enumerate(partes):
        trilha.append(audio)
        tempos += [(a + desloc, b + desloc) for a, b in palavras]
        desloc += dur
        if i < len(partes) - 1:
            trilha.append(np.zeros(int(pausas[i] * taxa), dtype=audio.dtype))
            desloc += pausas[i]
    if alvo and alvo > desloc + 0.05:
        trilha.append(np.zeros(int((alvo - desloc) * taxa), dtype=partes[0][0].dtype))
    pausa = sum(pausas) / len(pausas) if pausas else 0.0

    som = np.concatenate(trilha)
    if som.dtype != np.int16:
        som = np.clip(som, -1.0, 1.0)
        som = (som * 32767).astype(np.int16)
    with wave.open(str(pasta / "voice.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(taxa)
        f.writeframes(som.tobytes())

    # o motor de animacao le voice.mp3, entao escreve os dois
    subprocess.run(
        [get_ffmpeg_exe(), "-v", "error", "-y", "-i", str(pasta / "voice.wav"),
         "-b:a", "192k", str(pasta / "voice.mp3")],
        check=True,
    )

    cruas = (mostra or texto).split()
    escritas = [LIMPA.sub("", p) for p in cruas]
    escritas = [p for p in escritas if p]
    if len(escritas) != len(tempos):
        raise ValueError(
            f"O texto tem {len(escritas)} palavras e a voz produziu "
            f"{len(tempos)}. Se você passou MOSTRA, ele precisa ter a mesma "
            f"contagem de palavras do texto lido."
        )

    dados = [{"w": p, "s": round(a, 3), "e": round(b, 3)}
             for p, (a, b) in zip(escritas, tempos)]
    (pasta / "words.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    return dados, len(som) / taxa, pausa


def main():
    p = argparse.ArgumentParser(description="Narração grátis em pt-BR, com o tempo de cada palavra.")
    p.add_argument("pasta")
    p.add_argument("texto")
    p.add_argument("--alvo", type=float, default=None,
                   help="segundos em que a narração deve terminar")
    p.add_argument("--mostra", default=None,
                   help="o que aparece na legenda, se for diferente do que é lido")
    p.add_argument("--prende", action="append", default=[], metavar="PALAVRA=SEGUNDO",
                   help="fixa uma palavra num segundo exato; pode repetir")
    a = p.parse_args()
    presos = {}
    for par in a.prende:
        nome, _, seg = par.partition("=")
        presos[nome] = float(seg)
    dados, total, pausa = gerar(a.pasta, a.texto, a.alvo, a.mostra, presos)
    print(f"voz:      {Path(a.pasta) / 'voice.mp3'}")
    print(f"tempos:   {Path(a.pasta) / 'words.json'}")
    print(f"palavras: {len(dados)}")
    print(f"pausa:    {pausa:.2f} s entre frases, em média")
    print(f"duração:  {total:.2f} s" + (f"  (alvo {a.alvo})" if a.alvo else ""))
    for nome, seg in presos.items():
        alvo_limpo = LIMPA.sub("", nome).lower()
        caiu = next((d["s"] for d in dados if d["w"].lower() == alvo_limpo), None)
        if caiu is not None:
            print(f'  "{nome}" pedido em {seg:.2f} s, caiu em {caiu:.2f} s')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
