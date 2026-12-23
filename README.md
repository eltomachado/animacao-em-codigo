<h1 align="center">Animação em código</h1>

<p align="center"><b>Você conta a história. O Claude faz o boneco, a voz e o vídeo.</b></p>

<table align="center">
  <tr>
    <td align="center"><img src="imagens/ponte.gif" width="160" alt="Boneco corre enquanto a ponte desaba atrás dele e pula"><br><sub><b>A ponte que caiu</b></sub></td>
    <td align="center"><img src="imagens/duas-pontes.gif" width="160" alt="Uma ponte nova cai do céu ao lado da antiga, cheia de carros"><br><sub><b>As duas pontes</b></sub></td>
    <td align="center"><img src="imagens/lenha.gif" width="160" alt="Boneco corta lenha com um machado e amarra tudo nas costas"><br><sub><b>Um dia de lenha</b></sub></td>
    <td align="center"><img src="imagens/mosquitos.gif" width="160" alt="Dez mosquitos cercam um homem de touca verde deitado na cama"><br><sub><b>Dez mosquitos</b></sub></td>
  </tr>
</table>

<p align="center"><sub>Trechos sem som. O vídeo completo sai com voz, música e efeito sonoro.</sub></p>

<p align="center">Sai um vídeo em pé, com narração em português e legenda, pronto para Shorts, TikTok e Reels.</p>

## Como instalar

**1.** Abra o **Claude Code**.

**2.** Copie esta frase, cole e aperte Enter:

```
Instala isso pra mim: https://github.com/eltomachado/animacao-em-codigo
```

**3.** Ele pede permissão e instala tudo sozinho. Leva alguns minutos.

## Como fazer o seu vídeo

Conte a sua história:

```
Faz um vídeo animado com essa história: um homem fechou a janela para não entrar mosquito, e dormiu com dez do lado de dentro.
```

Ele mostra o texto, você aprova, e ele faz o vídeo. O dos mosquitos, ali em cima, saiu dessa frase.

## O que precisa

- Mac, ou Windows 10 ou 11
- Claude Code com a sua conta
- 2 GB livres

Não precisa de conta de voz, de crédito de vídeo nem de saber programar. A conversa gasta o seu plano do Claude. O desenho e a voz são feitos no seu computador.

## Deu erro?

Copie o erro, cole no Claude Code e escreva: **resolve isso pra mim**.

Se preferir instalar sem o Claude, baixe o zip no botão verde **Code** e siga o [LEIA-PRIMEIRO.pdf](LEIA-PRIMEIRO.pdf).

<details>
<summary><b>O que tem aqui dentro</b></summary>

| Arquivo | Para que serve |
|---|---|
| `CLAUDE.md` | O que o Claude lê para instalar |
| `skill/SKILL.md` | O que o Claude lê para fazer o vídeo |
| `instalar-windows.ps1`, `instalar-mac.sh` | Os instaladores |
| `ferramentas/gerar-voz.py` | Narração em português, com o segundo de cada palavra |
| `ferramentas/conferir.py` | Acha tela vazia e quadro errado no vídeo |
| `ferramentas/misturar-som.py` | Põe um som seu no vídeo |
| `modelo/`, `modelo-casa/` | Duas cenas prontas, uma na rua e uma dentro de casa |

Tudo é instalado em `animacao-em-codigo`, na sua pasta de usuário. Para desinstalar, salve os seus vídeos e apague essa pasta e a `.claude/skills/animacao-em-codigo`.

</details>

## De quem é cada parte

O motor é o [animation-engine](https://github.com/nocodehack/animation-engine), do NoCodeHack (Apache 2.0). A voz é o [Piper](https://pypi.org/project/piper-tts/) (GPL-3.0), voz Faber. O instalador baixa os dois da fonte oficial.

O passo a passo, o conferidor, a cena modelo e as regras são do [Elton Machado](https://www.youtube.com/@eltonmachadoIA). Detalhes em [LICENCAS.txt](LICENCAS.txt).

**Faça o seu boneco e a sua história.** Copiar a dos outros não constrói canal.
