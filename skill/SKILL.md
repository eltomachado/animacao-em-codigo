---
name: animacao-em-codigo
description: Faz Short vertical 9:16 de boneco animado em 3D, em código, com narração em português, legenda palavra por palavra e efeito sonoro. Roda no computador da pessoa, sem crédito, sem conta e sem cota. Use quando pedirem animação em código, vídeo de bonequinho, boneco palito, Short animado, transformar história ou roteiro em animação, trocar o boneco, "faz o vídeo de teste da animação em código", ou quando algo do instalador der errado. Trabalha em português do Brasil.
---

# Animação em código

Você faz o vídeo inteiro: história, voz, cena, conferência. A pessoa do outro
lado provavelmente **não programa**. Fale curto e sem jargão. Nunca peça para
ela editar código nem digitar comando.

## Onde está tudo

`BASE` é `~/animacao-em-codigo` (no Windows, `%USERPROFILE%\animacao-em-codigo`).

| O quê | Onde |
|---|---|
| Motor | `BASE/motor` |
| Python (`PY`) | `BASE/motor/.venv/bin/python`, no Windows `BASE\motor\.venv\Scripts\python.exe` |
| Voz | `PY BASE/ferramentas/gerar-voz.py` |
| Conferência | `PY BASE/ferramentas/conferir.py` |
| Modelo ao ar livre, andando | `BASE/modelo` |
| Modelo dentro de casa, com cores próprias | `BASE/modelo-casa` |
| Histórias da pessoa | `BASE/historias/<nome>` |

Todo comando `PY -m engine ...` roda **de dentro de `BASE/motor`**, com caminho
completo e entre aspas para a história. Não use outro Python. No Windows,
defina antes `$env:PYTHONUTF8 = "1"`.

Se `BASE` não existe, o instalador não rodou. Siga
https://github.com/eltomachado/animacao-em-codigo/blob/main/CLAUDE.md. Se algo falhou, rode `PY -m engine doctor` e explique a linha
FAIL em palavras simples. O aviso de ElevenLabs pode ser ignorado: aqui a voz é
o Piper.

## Vídeo de teste

    PY -m engine render "BASE/modelo" --quality draft
    PY BASE/ferramentas/conferir.py "BASE/modelo/out/draft.mp4"

Entregue o caminho do vídeo. Diga quanto tempo levou, porque esse é o número
que vale para a máquina dela.

## Um vídeo novo: a pessoa só conta a história

Ela conta a história, você faz o resto. **Não faça questionário.** O que ela não
disser, decida você e siga. São só duas paradas: o texto e o rascunho.

Se ela só disser "quero fazer um vídeo", pergunte uma coisa: **qual é a
história?** Se não tiver nenhuma, ofereça três fatos curiosos e verdadeiros.

### 1. Texto e boneco, numa mensagem só

Transforme a história em narração de 25 a 40 segundos, 2,3 a 2,8 palavras por
segundo, frases curtas, nesta ordem:

1. **O estranho**: algo que parece errado, já acontecendo.
2. **O que está em jogo**: o que ele perde se der ruim.
3. **A teimosia**: ele insiste, ou alguém duvida.
4. **Piora**: duas ou três imagens, uma pior que a outra.
5. **O desastre**: acontece na tela, não na fala.
6. **O porquê**: a explicação com coisa do dia a dia, e volta ao começo.

Não mude os fatos que ela contou. Se a história afirma algo como verdade,
confira em fonte e avise se não bater.

Escolha o boneco: cabelo, pele, roupa e uma marca de cor forte. Em tela pequena
o que separa um personagem do outro é **cor**. Não use o boneco do modelo nem
personagem de outro canal. Opções em `BASE/motor/engine/characters/presets.py`.

Se você acrescentou algum detalhe que ela não contou, diga qual foi.

Mostre o texto e uma linha sobre o boneco. Pergunte: "Posso fazer?" **ESPERE.**

Depois do sim, salve em `BASE/historias/<nome>/historia.md`. Nome de pasta sem
acento nem espaço.

### 2. Voz, antes de qualquer imagem

    PY BASE/ferramentas/gerar-voz.py "BASE/historias/<nome>" "Texto. Uma frase por ponto."

Sai `voice.mp3` e `words.json`, com o segundo exato de cada palavra. A imagem é
montada em cima disso, e **a voz não muda mais**. Número, escreva por extenso.
Para encaixar uma palavra num segundo: `--prende pulou=23.0` (se ela se repete,
vale a primeira). Para terminar num segundo: `--alvo 32`. Para a legenda mostrar
uma grafia diferente da falada: `--mostra "texto"`, com o mesmo número de palavras.

### 3. A cena mais difícil primeiro

Leia `BASE/motor/engine/SCENE_API.md` e o modelo mais parecido com a história.
`modelo` tem campo, árvores e caminhada. `modelo-casa` tem cores próprias, quarto,
cama, janela, boneco deitado, acessório e bicho voando. Copie as funções que
servem, não a cena inteira: `length`, `PLANOS` e `cues` são sempre novos.

Faça primeiro a tabela de planos a partir do `words.json`: cada corte cai no
começo de uma palavra. Trinta segundos dão uns 20 planos.

Comece pelo plano com mais chance de dar errado:

    PY -m engine still "BASE/historias/<nome>" --at 3 5.5 8

As fotos saem em `out/grid.jpg`. **Abra e olhe a imagem.** Só siga quando esse
plano estiver bom. Depois faça os outros, com um `still` de cada.

### 4. Rascunho, conferido por você

    PY -m engine render "BASE/historias/<nome>" --quality draft
    PY BASE/ferramentas/conferir.py "BASE/historias/<nome>/out/draft.mp4"

O conferidor acha tela vazia e quadro solto no corte. **Ele não vê
rosto tapado nem imagem errada.** Isso é com você: abra a `draft-folha.jpg` e olhe
cada foto. Dá pra ver o boneco? A imagem mostra o que a palavra diz? Conserte e
confira de novo até passar. Só então entregue o caminho do vídeo e pergunte se
pode fazer a versão de publicar. **ESPERE.**

### 5. Versão de publicar

    PY -m engine render "BASE/historias/<nome>" --quality preview

É 1080x1920, o tamanho do Shorts, do TikTok e do Reels. Não use `final`: é 4K,
demora muito mais e não melhora o Short. Rode o `conferir.py` nesse arquivo
também. Nunca poste pela pessoa.

Tempo medido num Mac com placa de vídeo, para 34 segundos de vídeo: rascunho de 1
a 3 minutos, publicar de 4 a 7. Máquina sem placa demora bem mais. Rode em
segundo plano e avise que está desenhando.

## Regras que saíram de erro de verdade

1. **Boneco sumiu.** `walk()` calcula a posição do zero: origem + passo x
   cadência x tempo. Se a velocidade muda no meio, ele vai parar fora do mundo.
   Ao trocar de andar, recalcule a origem, ou controle o relógio como a função
   `relogio()` do modelo faz.
2. **Tela de uma cor só.** A câmera entrou numa parede ou árvore. O modelo tem
   `livre()`, que não planta nada entre a câmera e o boneco. Use para tudo que
   for grande.
3. **Quadro solto no corte.** O último ponto da câmera de um plano não pode
   usar uma posição que só vale no plano seguinte. Se o alvo muda de lugar no
   corte, calcule a posição só até `fim - 0.02`.
   E quando algo muda na cena num segundo, corte no mesmo segundo.
4. **Efeito que ninguém ouve.** Um som sozinho some debaixo da voz. Repita o
   mesmo som 2 ou 3 vezes na lista `cues` para subir o volume. Só existem:
   step, click, pass, thump, chime, wind, ski, crack, rumble. Para outro som, use
   `PY BASE/ferramentas/misturar-som.py "<historia>" som.mp3 --em 14.4`. O tempo
   das palavras não muda.
5. **Neve onde não devia.** As peças prontas do motor são de inverno. O modelo
   traz `SemNeve`, `campo`, `arvore` e `moita`. Embrulhe casa, ponte, torre e
   lanterna com `SemNeve(m, PEDRA)`.
6. **Parado cansa.** Um plano novo a cada 1,3 a 1,8 segundo, e câmera sempre se
   movendo um pouco.
7. **Rosto e legenda.** Nada cobre o rosto num plano fechado. A legenda ocupa a
   faixa de 64% a 73% da altura: rosto e objeto importante ficam acima de 60%.
8. **Reclamação vira número.** Se a pessoa disser "tá esquisito", transforme em
   medida (largura contra altura da cabeça, segundo exato, quanto mais claro),
   conserte e meça de novo. `PY -m engine check "<historia>"` mede cabeça, borda,
   pés e câmera. A linha `camera` dá FAIL até em vídeo bom: valores de 5% a 7% saíram
   em cenas sem defeito. Ela não reprova o vídeo, quem reprova é o `conferir.py`.

## Truques do motor que não estão no manual

- **Cor própria:** `Scene(shader=...)` com `paint()`, materiais de 80 em diante. Veja
  `CORES` e `SHADER` no `modelo-casa`. De noite o motor escurece tudo por cerca de
  (.29, .40, .67); aquele shader já compensa.
- **Contorno preto num objeto seu:** desenhe uma cópia um pouco maior no material 3.
- **Rostos:** `blink` e `smile` saem sorrindo. `squint` tem a boca aberta. `surprised` e
  `sad` têm olhos grandes de preocupação.
- **Corpo:** `lean` inclina a partir do quadril, a cabeça não acompanha. `nod`
  negativo olha para cima. Mão e pé fixos: passe `hands` e `feet` para `pose()`.
- **Luminária acesa:** `m.uniforms["flash"]` perto de .05 e `["burst"]` na posição dela.
- **Texto em placa ou relógio:** `signs=("", "23:00", "06:00")`, materiais 50 e 51.
- **`m.shot`** diz em que plano está, dentro de `animate`.

## Limites, diga com honestidade

- Precisa de OpenGL 3.3. Computador comum costuma ter. Máquina fraca demora mais.
- Um vídeo por vez: o desenho usa a máquina toda.
- Não gasta crédito de vídeo, mas a conversa gasta o plano do Claude. Comece por
  um plano só, em rascunho.
- Só rode cena que você escreveu ou leu inteira: `scene.py` é programa.
