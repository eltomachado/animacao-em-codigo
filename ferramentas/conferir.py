"""Olha o vídeo quadro a quadro, porque com ele rodando ninguém vê o defeito.

    conferir.py video.mp4

Procura quadro vazio (câmera dentro de parede, tela preta) e quadro solto
(um quadro do plano errado bem na hora do corte). Mede o volume. Salva
`<nome do vídeo>-folha.jpg` ao lado dele, com duas fotos por segundo.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF, L, A = get_ffmpeg_exe(), 54, 96


def le(*args):
    return subprocess.run([FF, "-v", "error", *args], check=True, stdout=subprocess.PIPE).stdout


def soltos(q):
    """Um a três quadros diferentes entre dois cortes, com calma em volta."""
    d = np.concatenate([[0], np.abs(np.diff(q[:, :60], axis=0)).mean((1, 2, 3)), [0, 0]])
    achou = []
    for i in range(2, len(q)):
        for n in (1, 2, 3):
            if i + n < len(q) and d[i] > 14 and d[i + n] > 14 and max(d[i - 1], d[i + n + 1]) < 6:
                achou.append(i)
                break
    return achou


def main():
    v = Path(sys.argv[1]).resolve()
    q = np.frombuffer(le("-i", str(v), "-vf", f"scale={L}:{A},format=rgb24", "-f", "rawvideo", "-"),
                      np.uint8).reshape(-1, A, L, 3).astype(np.int16)
    g = q[:, :60].mean(3)
    vazios = np.where((g.mean((1, 2)) < 28) | (g.std((1, 2)) < 9))[0]
    som = np.frombuffer(le("-i", str(v), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"), "<f4")
    folha = v.with_name(v.stem + "-folha.jpg")
    linhas = -(-len(q) // (15 * 12))
    le("-y", "-i", str(v), "-vf", f"fps=2,scale=150:-1,tile=12x{linhas}:padding=3",
       "-frames:v", "1", str(folha))

    def quando(xs):
        return ", ".join(f"{x / 30:.2f}s" for x in xs[:15]) or "nenhum"
    s = soltos(q)
    print(f"duração        {len(q) / 30:.1f} s ({len(q)} quadros)")
    print(f"quadro vazio   {quando(vazios)}")
    print(f"quadro solto   {quando(s)}")
    print(f"volume médio   {20 * np.log10(np.sqrt((som ** 2).mean()) + 1e-9):.1f} dB")
    print(f"folha          {folha}")
    return 1 if len(vazios) or s else 0


if __name__ == "__main__":
    raise SystemExit(main())
