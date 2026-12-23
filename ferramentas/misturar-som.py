"""Põe um som seu na trilha, quando o motor não tem esse som (buzina, latido).

    misturar-som.py PASTA som.mp3 --em 14.4 --volume -10

O segundo de cada palavra não muda. Na primeira vez guarda a narração original
em `voz-limpa.mp3`. Para recomeçar, copie ela de volta por cima de `voice.mp3`.
Use só som que você gravou, gerou ou tem licença para usar.
"""
import argparse
import shutil
import subprocess
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

p = argparse.ArgumentParser(description="Mistura um som na narração, no segundo pedido.")
p.add_argument("pasta")
p.add_argument("som")
p.add_argument("--em", type=float, default=0.0, help="segundo em que o som começa")
p.add_argument("--volume", type=float, default=-10.0, help="em dB; mais negativo é mais baixo")
a = p.parse_args()

voz = Path(a.pasta) / "voice.mp3"
limpa = voz.with_name("voz-limpa.mp3")
nova = voz.with_name("mistura.tmp.mp3")
if not limpa.exists():
    shutil.copy2(voz, limpa)
ms = round(a.em * 1000)
filtro = (f"[1:a]volume={a.volume}dB,adelay={ms}:all=1[s];"
          "[0:a][s]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.98:level=0:latency=1[m]")
subprocess.run([get_ffmpeg_exe(), "-v", "error", "-y", "-i", str(voz), "-i", a.som,
                "-filter_complex", filtro, "-map", "[m]", "-b:a", "192k", str(nova)], check=True)
nova.replace(voz)
print(f"pronto: {voz}\noriginal guardada em: {limpa}")
