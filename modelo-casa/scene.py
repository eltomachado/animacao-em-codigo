"""Segundo modelo: cena DENTRO DE CASA, 34 segundos, 23 planos.

Copie daqui o que a sua historia precisar:
  CORES e SHADER   cores proprias, materiais de 80 em diante
  bola()           objeto com o mesmo contorno preto do boneco
  quarto()         paredes, chao, cama e moveis
  janela()         janela que abre, de dia e de noite
  deitado()        boneco deitado, com coberta
  touca()          acessorio preso na cabeca
  voa()            bicho voando em volta de um ponto
  PLANOS           a tabela de cortes, casada com words.json
"""
from math import sin, cos, pi
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.animation import walk, gesture, turn
from engine.characters import pose
from engine.characters.presets import CharacterSpec
from engine.core import V, rot, tilt, roll, unit, ease, lerp, eye3, align

FIM = 34.4
# ------------------------------------------------------------ cores (80 a 99)
CORES = {
    80: (.42, .62, .66),   # parede
    81: (.70, .45, .28),   # chao
    82: (.97, .93, .84),   # branco de moldura
    83: (.46, .27, .20),   # madeira escura
    84: (.20, .78, .66),   # touca
    85: (1.0, .97, .90),   # pompom, travesseiro
    86: (.23, .40, .78),   # coberta
    87: (.95, .30, .36),   # picada
    88: (.95, .76, .30),   # latao
    89: (.55, .82, .97),   # vidro de dia
    90: (.55, .52, .62),   # mosquito, corpo
    91: (.96, .96, .98),   # mosquito, listra e olho
    92: (.12, .09, .16),   # pupila, bico, pernas
    93: (.80, .93, 1.0),   # asa
    94: (.92, .10, .16),   # barriga cheia
    95: (.10, .16, .36),   # vidro de noite
    96: (1.1, 1.05, .80),  # lua, abajur
    97: (.78, .80, .86),   # aluminio
    98: (.36, .66, .42),   # verde
    99: (.95, .55, .25),   # laranja
    100: (1.0, .74, .22),  # barra e pompom
    101: (.82, .25, .28),  # vermelho de tapete, caneca e tampa
}
SHADER = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k<80)return;
    vec3 c=vec3(1.);
""" + "".join(f"    if(k=={k})c=vec3({r:.3f},{g:.3f},{b:.3f});\n" for k, (r, g, b) in CORES.items()) + """
    if(k==81)c*=.90+.14*step(.5,fract(p.x*.62))+.05*sin(p.z*3.+floor(p.x*1.24)*2.);
    if(k==80)c*=(p.y<1.25?.80:1.)*(.97+.05*step(.5,fract((p.x+p.z)*.7)));
    if(k==86&&fract(p.z*.9)<.16)c=vec3(.96,.88,.66);
    float s=.66+.40*smoothstep(-.7,.95,.55*n.y+.45*n.z+.35*n.x);
    if(k==89||k==95||k==96)s=1.;
    c*=s;
    vec3 noite=vec3(.58,.68,1.02);
    if(k>=90&&k<=94)noite=vec3(.86,.90,1.08);
    if(k==84||k==87||k==100)noite=vec3(.80,.72,.95);
    if(k==96||k==95)noite=vec3(1.);
    if(flash>0.)c*=vec3(.92,.82,.70);
    col=c*mix(vec3(1.),noite/vec3(.294,.401,.668),step(.5,storm));
}
"""


def bola(m, p, r, k, R=eye3, n=13, q=9, traco=.018):
    """Bola com contorno preto, no estilo do boneco."""
    r = np.broadcast_to(np.asarray(r, float), (3,))
    m.ball(p, r, k, 0, R, n, q)
    if traco:
        m.ball(p, r + traco, 3, 0, R, n, q)


# ------------------------------------------------------------------- mosquito
def mosquito(m, p, frente, s=1., t=0., i=0, cheio=0.):
    f = unit(np.asarray(frente, float))
    yaw, pitch = np.arctan2(f[0], f[2]), -np.arcsin(np.clip(f[1], -1, 1))
    R = rot(yaw) @ tilt(pitch) @ roll(.12 * sin(9 * t + i))

    def L(x, y, z):
        return p + R @ (V(x, y, z) * s)
    c = 1 + 1.1 * cheio
    T = R @ tilt(.35)
    bola(m, L(0, -.06 * c, -.23), V(.095 * c, .095 * c, .21 + .04 * cheio) * s, 94 if cheio > .3 else 90, T, traco=.02 * s)
    if cheio <= .3:
        for z in (-.15, -.27):
            bola(m, L(0, -.075 - .3 * (z + .2) * -.35, z), V(.099, .099, .022) * s, 91, T, 11, 7, 0)
    bola(m, L(0, .03, 0), V(.105, .11, .12) * s, 90, R, traco=.02 * s)
    bola(m, L(0, .04, .17), V(.10, .10, .10) * s, 90, R, traco=.02 * s)
    for d in (-1, 1):
        bola(m, L(.068 * d, .10, .21), V(.066, .075, .06) * s, 91, R, 11, 8, .013 * s)
        m.ball(L(.074 * d, .10, .262), V(.028, .034, .02) * s, 92, 0, R, 8, 6)
        bate = .75 * sin(47 * t + i * 1.7)
        W = R @ rot(-d * .5) @ roll(d * (.35 + bate))
        m.ball(L(.03 * d, .12, -.02) + W @ (V(.21 * d, 0, -.05) * s), V(.21, .012, .085) * s, 93, 0, W, 12, 7)
        for z in (.05, -.02, -.09):
            j = L(.17 * d, -.02, z * 1.8)
            m.rod(L(.06 * d, -.03, z), j, .009 * s, 92, 0, 5)
            m.rod(j, L(.20 * d, -.24, z * 2.3 - .03), .009 * s, 92, 0, 5)
    m.rod(L(0, .02, .25), L(0, -.05, .52), .014 * s, 92, 0, 6)


def voa(i, t, c, r, vel=1.):
    """Voo em volta de `c`: posicao e direcao."""
    f = i * 2.39996
    w = vel * (1.5 + .23 * (i % 4)) * (1 if i % 2 else -1)

    def p(t):
        return np.asarray(c) + V(
            r[0] * (.72 + .28 * cos(i)) * cos(w * t + f) + .07 * sin(8 * t + i),
            r[1] * sin(1.3 * w * t + 2 * f) + .06 * sin(11 * t + 2 * i),
            r[2] * sin(w * t + f))
    a = p(t)
    return a, p(t + .03) - a


# --------------------------------------------------------------------- boneco
homem = CharacterSpec("Homem", "plain", skin="#efb98c", body="#f2bf3a", clothes="#fff0ca",
                      hair="#2a1a1c", hat="#e64a3f", ratio=1.06, band=(1.02, 1.10))
PICADAS = [(.24, -.22, .40), (-.27, -.08, .39), (.05, .24, .43), (-.12, -.33, .33), (.36, .06, .30)]


def touca(m, h, H, t, picadas=0):
    def L(x, y, z):
        return h + H @ V(x, y, z)
    for r, k in ((0, 100), (.02, 3)):
        m.shape(h, [.01, .50 + r, .545 + r, .53 + r, .46, .01], [.16 - r, .16 - r, .22, .31 + r, .335 + r, .335 + r], k, 0, H, 37, .97)
    q = [L(0, .22, 0), L(.03, .52, -.04), L(.17, .72, -.08), L(.40, .74, -.08), L(.60 + .03 * sin(5 * t), .52, -.04)]
    raio = [.515, .40, .25, .15, .07]
    u = np.linspace(0, 4, 21)
    c = np.stack([np.interp(u, range(5), [a[j] for a in q]) for j in range(3)], 1)
    rr = np.interp(u, range(5), raio)
    c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    g = np.linspace(0, 2 * pi, 25)
    eixo = unit(np.gradient(c, axis=0))
    tubo, casca = [], []
    for a, e, r in zip(c, eixo, rr):
        A = align(e)
        anel = np.outer(np.sin(g), A[:, 0]) + np.outer(np.cos(g), A[:, 2])
        tubo.append(a + r * anel)
        casca.append(a + (r + .024) * anel)
    m.add(np.array(tubo), 84)
    m.add(np.array(casca), 3)
    bola(m, q[-1], .125, 100, traco=.022)
    for x, y, z in PICADAS[:picadas]:
        p = L(x, y, z)
        bola(m, p, (.062, .062, .05), 87, H, 11, 8, .012)


def deitado(m, t, cara, nod=.05, vira=0., maos=True, picadas=0):
    y = .03 * sin(1.9 * t)
    h, H = pose(m, t * .35, homem, V(1.1, .03 + y * .3, -2.05), lean=-.58, nod=nod - .16, turn=vira,
                feet=[(V(.92, 1.0, -.2), None), (V(1.28, 1.0, -.2), None)],
                hands=[V(.50, 1.86 + y, -1.75), V(1.70, 1.86 + y, -1.75)], expression=cara, id="cama")
    touca(m, h, H, t, picadas)
    a = np.linspace(-1.75, 1.75, 41)
    z = np.linspace(-1.95, .72, 27)
    A, Z = np.meshgrid(a, z)
    X = 1.1 + np.clip(A, -1.36, 1.36)
    alto = 1.03 + (.62 + y) * np.exp(-((A / .62) ** 2)) * (1 - .55 * np.clip((Z + 1.95) / 2.6, 0, 1))
    alto += .03 * np.sin(5 * Z + 3 * A)
    Y = alto - np.maximum(0, abs(A) - 1.36) * 1.6
    m.add(np.stack((X, Y, Z), 2)[::-1], 86, closed=False)
    for x in (.0, ):
        m.rod(V(-.24, 1.06, -1.95), V(2.44, 1.06, -1.95), .05, 85)
    return h, H


# --------------------------------------------------------------------- moveis
JX, JY, JZ = -2.0, 3.05, -3.93


def janela(m, c, vidro, sobe=0., lua=False, fora=1):
    """Janela de guilhotina. `sobe` = quanto a folha de baixo esta aberta."""
    c = np.asarray(c, float)
    m.box(c, (2.0, 2.7, .04), vidro)
    if lua:
        m.ball(c + V(.45, .75, .03 * fora), (.30, .30, .01), 96, n=24, m=12)
        for x, y in ((-.6, .9), (-.2, .45), (.7, .1), (-.75, .2)):
            m.ball(c + V(x, y, .03 * fora), (.03, .03, .01), 96, n=8, m=6)
    f = .12 * fora
    for d in (-1, 1):
        m.box(c + V(1.08 * d, 0, f / 2), (.18, 3.0, .24), 82)
        m.box(c + V(0, 1.43 * d, f / 2), (2.34, .18, .24), 82)
    m.box(c + V(0, -1.60, f), (2.6, .12, .42), 82)
    # folha de cima parada, folha de baixo correndo
    m.box(c + V(0, .02, f * .5), (2.0, .11, .10), 82)
    b = c + V(0, sobe, f)
    m.box(b + V(0, -.02, 0), (2.0, .13, .10), 82)
    m.box(b + V(0, -1.29, 0), (2.0, .14, .10), 82)
    for d in (-1, 0, 1):
        m.box(b + V(.96 * d, -.65, 0), (.10 if d else .06, 1.3, .08), 82)


def trinco(m, c, a):
    """a=0 aberto, a=1 fechado."""
    c = np.asarray(c, float)
    bola(m, c, (.17, .10, .06), 88, traco=.02)
    R = roll(lerp(1.35, 0., a))
    m.box(c + R @ V(.20, 0, .08), (.42, .085, .07), 88, 0, R)
    bola(m, c + R @ V(.42, 0, .08), .075, 88, traco=.018)


def quarto(m):
    m.box(V(0, -.1, 3), (10, .2, 14.4), 81)
    m.box(V(0, 4, -4.1), (10, 8.4, .2), 80)
    m.box(V(-4.8, 4, 3), (.2, 8.4, 14.4), 80)
    m.box(V(4.8, 4, 3), (.2, 8.4, 14.4), 80)
    m.box(V(0, 4, 10), (10, 8.4, .2), 80)
    m.box(V(0, .15, -3.95), (9.6, .3, .1), 82)
    m.box(V(1.2, 2.2, 9.86), (2.3, 4.4, .1), 83)          # porta
    m.ball(V(.35, 2.1, 9.75), .11, 88)
    # cama
    m.box(V(1.1, 1.3, -3.88), (3.0, 2.6, .2), 83)
    m.box(V(1.1, .45, -1.6), (2.8, .5, 4.6), 83)
    m.box(V(1.1, .82, -1.6), (2.66, .42, 4.5), 85)
    m.box(V(1.1, .75, .80), (3.0, 1.2, .16), 83)
    m.ball(V(1.1, 1.95, -3.42), (1.12, .80, .34), 85, 0, tilt(-.22), 28, 16)
    # criado-mudo
    m.box(V(-.98, .6, -3.45), (.9, 1.2, .8), 83)
    m.box(V(-.98, .75, -3.03), (.72, .36, .04), 99)
    m.ball(V(-.98, .75, -2.98), .05, 88)
    # quadro
    m.box(V(3.45, 4.0, -3.96), (1.2, 1.5, .08), 83)
    m.box(V(3.45, 4.0, -3.91), (1.0, 1.3, .04), 98)
    m.ball(V(3.45, 3.95, -3.88), (.28, .34, .02), 99)
    # tapete
    m.ball(V(-1.7, .01, -.6), (1.5, .03, 1.9), 101, n=36, m=8)
    m.ball(V(-1.7, .025, -.6), (1.2, .03, 1.55), 85, n=36, m=8)


TX, PX, OX = 60., -60., 120.   # trabalho, panela, lado de fora


def world(m):
    quarto(m)
    # escritorio
    m.box(V(TX, -.1, 0), (14, .2, 14), 81)
    m.box(V(TX, 4, -3), (14, 9, .2), 82)
    m.box(V(TX, 1.45, 1.1), (3.6, .16, 1.3), 83)
    for d in (-1, 1):
        m.box(V(TX + 1.6 * d, .7, 1.1), (.16, 1.4, 1.1), 83)
    for j in range(7):
        m.box(V(TX - 1.25 + .03 * sin(3 * j), 1.58 + .09 * j, 1.1), (.75, .07, .55), 82 if j % 2 else 89, 0, rot(.2 * sin(5 * j)))
    m.shape(V(TX + 1.2, 1.53, 1.3), [.01, .17, .18, .18, .15, .01], [0, 0, .05, .38, .38, .30], 101)
    m.box(V(TX - 1.6, 4.6, -2.86), (1.3, 1.3, .08), 83)
    m.ball(V(TX - 1.6, 4.6, -2.8), (.55, .55, .03), 85, n=28)
    m.box(V(TX - 1.6, 4.75, -2.74), (.05, .36, .03), 92)
    m.box(V(TX - 1.48, 4.6, -2.74), (.28, .05, .03), 92)
    # cozinha
    m.box(V(PX, 4, -3), (16, 12, .2), 98)
    m.box(V(PX, .5, 0), (9, 1, 5.4), 82)
    m.box(V(PX, 1.03, 0), (3.6, .08, 3.2), 92)
    for j in range(4):
        m.shape(V(PX, 1.05 + j * .001, 0), [.5 + .24 * j, .55 + .24 * j], [.03, .035], 97, 0, eye3, 40)
    # lado de fora
    m.box(V(OX, 3, -.35), (16, 14, .3), 99)
    for j in range(-6, 14):
        m.box(V(OX, j * .5, -.19), (16, .03, .02), 82)


# --------------------------------------------------------------------- planos
# nome, inicio, fim, camera no inicio, no fim, mira no inicio, no fim, fov, luz
N, D = "night", "noon"
PLANOS = [
    ("nariz",     0.00, 1.60, (3.0, 3.7, 0.9), (2.5, 3.5, 0.5), (0.85, 2.25, -3.0), (0.85, 2.3, -3.0), 42, N),
    ("trancada",  1.60, 3.02, (-1.2, 3.3, 1.6), (-1.5, 3.2, .5), (-2, 2.65, -4), (-2, 2.75, -4), 50, N),
    ("dez",       3.02, 5.03, (0.3, 4.9, 3.6), (0.6, 4.7, 2.8), (1.1, 2.45, -2.6), (1.1, 2.45, -2.6), 52, N),
    ("relogio",   5.03, 6.42, (-0.3, 2.7, 0.4), (-0.6, 2.6, -0.3), (-0.95, 1.2, -3.4), (-0.95, 1.25, -3.4), 46, N),
    ("virado",    6.42, 8.28, (TX + 1.1, 3.2, 7.6), (TX + .6, 3.0, 6.6), (TX, 2.05, .2), (TX, 2.0, .2), 40, D),
    ("fechou",    8.28, 10.12, (.9, 3.4, 2.9), (.5, 3.3, 2.2), (-1.8, 2.2, -3), (-1.8, 2.3, -3), 50, D),
    ("trinco",   10.12, 11.72, (-1.5, 3.6, -1.0), (-1.75, 3.45, -1.5), (-1.95, 2.85, -3.9), (-1.95, 2.95, -3.9), 44, D),
    ("deitou",   11.72, 13.36, (0.0, 4.0, 1.9), (0.4, 3.8, 1.3), (1.1, 2.2, -3), (1.1, 2.25, -3), 42, D),
    ("escuro",   13.36, 14.40, (-1.6, 4.5, 5.4), (-1.2, 4.3, 4.6), (0.0, 2.0, -3), (0.1, 2.0, -3), 48, N),
    ("um",       14.40, 15.60, (-0.5, 3.6, 1.5), (-0.2, 3.5, 1.0), (0.45, 2.5, -3), (0.55, 2.5, -3), 46, N),
    ("tres",     15.60, 16.86, (1.3, 4.1, 1.6), (1.1, 4.0, 1.1), (1.1, 2.3, -3), (1.1, 2.35, -3), 44, N),
    ("acorda",   16.86, 18.08, (2.0, 4.0, 1.3), (1.7, 3.9, 0.8), (1.1, 2.45, -3), (1.1, 2.5, -3), 42, N),
    ("ataque",   18.08, 19.62, (-0.7, 5.6, 1.8), (-0.2, 5.2, 1.1), (1.05, 2.4, -2.7), (1.1, 2.45, -2.8), 48, N),
    ("correu",   19.62, 21.00, (-2.9, 3.3, -3.3), (-2.6, 3.1, -3.3), (-1.8, 2.2, 2), (-1.7, 2.1, 1), 58, D),
    ("fechada",  21.00, 22.60, (.9, 3.5, 1.6), (.4, 3.4, 1.0), (-1.9, 2.4, -3), (-1.9, 2.45, -3), 50, D),
    ("deixou",   22.60, 23.76, (-1.0, 3.3, -.2), (-1.35, 3.15, -.8), (-1.95, 2.8, -3.9), (-1.95, 2.85, -3.9), 48, D),
    ("cara",     23.76, 25.05, (-2.7, 3.4, -3.2), (-2.4, 3.3, -2.9), (-1.75, 2.45, .3), (-1.75, 2.5, .3), 46, D),
    ("panela",   25.05, 26.66, (PX + 1.3, 5.2, 6.2), (PX + .9, 4.8, 5.6), (PX, 2.0, 0), (PX, 2.05, 0), 44, D),
    ("tampa",    26.66, 28.04, (PX - .8, 3.0, 5.2), (PX - .4, 2.9, 4.8), (PX, 1.75, 0), (PX, 1.8, 0), 44, D),
    ("entrar",   28.04, 29.38, (OX + .9, 3.7, 4.6), (OX + .6, 3.6, 4.1), (OX, 2.6, 0), (OX, 2.65, 0), 46, D),
    ("sair",     29.38, 31.20, (-1.0, 3.7, .6), (-1.4, 3.6, .1), (-2, 2.6, -4), (-2, 2.65, -4), 50, D),
    ("jantar",   31.20, 32.42, (-0.6, 3.6, 5.6), (-0.7, 3.5, 4.9), (-1.4, 2.55, -1.2), (-1.4, 2.6, -1.2), 46, D),
    ("ele",      32.42, FIM, (-1.0, 3.5, 4.7), (-1.15, 3.4, 4.1), (-1.4, 2.75, -1.2), (-1.4, 2.8, -1.2), 46, D),
]
shots = []
for nome, a, b, c0, c1, m0, m1, fov, luz in PLANOS:
    b -= .02
    shots.append(Shot(nome, a, [(a, c0, m0, fov), (b, c1, m1, fov)], light=luz, sd=.12,
                      shadow=((c1[0], 0, 0), 14)))
INI = {p[0]: p[1] for p in PLANOS}


# ------------------------------------------------------------------- animacao
def animate(m, t):
    s = m.shot

    noite = s in ("nariz", "trancada", "dez", "relogio", "escuro", "um", "tres", "acorda", "ataque")
    lamp = s in ("fechou", "trinco", "deitou")
    CAMA = V(1.1, 2.5, -2.55)
    if lamp:
        m.uniforms["flash"] = .055
        m.uniforms["burst"] = (-.98, 2.2, -3.2)

    # ---- quarto que muda
    if s not in ("virado", "panela", "tampa", "entrar"):
        sobe = 1.25 * (1 - ease(8.55, 9.15, t)) if s == "fechou" else 0
        janela(m, (JX, JY, JZ), 95 if noite or lamp else 89, sobe, noite or lamp)
        trinco(m, V(JX, JY + .02, JZ + .23), ease(10.62, 10.95, t) if s in ("fechou", "trinco") else 1.)
        # abajur e relogio
        o = V(-1.2, 1.2, -3.6)
        m.shape(o, [.01, .16, .16, .03, .03, .01], [0, 0, .05, .08, .5, .5], 88)
        m.shape(o, [.30, .19, .01], [.42, .85, .85], 96 if lamp else 85, 0, eye3, 24)
        m.box(V(-.82, 1.42, -3.25), (.64, .38, .28), 92)
        m.box(V(-.82, 1.42, -3.10), (.58, .32, .03), 50 if noite or lamp else 51)

    # ---- noite
    if s == "nariz":
        h, H = deitado(m, t, "blink", nod=.12)
        p = h + H @ V(0, .02, .56)
        chega = 1 - ease(-.5, .55, t)
        mosquito(m, p + V(-.5, .9, .5) * chega + V(-.22, .16 + .012 * sin(20 * t), .22), V(.55, -.35, -.8), .72, t, 0)
        for i in (1, 2):
            a, d = voa(i, t, h + V(0, .55, .5), (.95, .25, .4))
            mosquito(m, a, d, .7, t, i)
    elif s == "trancada":
        deitado(m, t, "blink")
        for i in range(2):
            a, d = voa(i + 3, t, V(-1.9, 2.6, -2.6), (.8, .5, .3))
            mosquito(m, a, d, .8, t, i)
    elif s == "dez":
        deitado(m, t, "blink")
        for i in range(10):
            a, d = voa(i, t, V(1.0, 3.35 + .5 * sin(i * 1.9), -1.7), (1.35, .3, .8))
            mosquito(m, a, d, 1.0 * ease(3.0 + .09 * i, 3.25 + .09 * i, t) + .01, t, i)
    elif s == "relogio":
        deitado(m, t, "blink")
        a, d = voa(2, t, V(-.75, 2.35, -2.9), (.35, .12, .25))
        mosquito(m, a, d, .8, t, 2)
    elif s == "virado":
        cai = ease(6.7, 7.75, t) - ease(7.80, 7.95, t) * .55
        h, H = pose(m, t, homem, V(TX, 0, 0), nod=.05 + .62 * cai, lean=.05 + .20 * cai, turn=.12,
                    hands=[V(TX - .55, 1.60, .85), V(TX + .60, 1.60, .85)],
                    expression="squint" if t < 7.80 else "surprised", id="trab")
        touca(m, h, H, t, 5)

    # ---- como ele fechou
    elif s in ("fechou", "trinco"):
        yb = JY - 1.29 + 1.25 * (1 - ease(8.55, 9.15, t))
        pux = s == "fechou"
        mao = V(JX + .05, JY + .02, JZ + .45)
        if pux:
            hs = [V(JX + .45, yb, JZ + .28), V(JX - .45, yb, JZ + .28)]
        else:
            hs = [None, V(JX + .42 * sin(ease(10.62, 10.95, t) * 1.5), JY + .42 * (1 - ease(10.62, 10.95, t)), JZ + .40)]
        x = JX if pux else JX + 1.35
        h, H = pose(m, t, homem, V(x, 0, -2.72), yaw=pi - (.8 if pux else 0), turn=-1.05 if pux else .9,
                    lean=.10, nod=.05, hands=hs, expression="smile" if t > 9.1 else "determined", id="jan")
        touca(m, h, H, t)
        if pux:
            for i in range(4):          # e eles ja estavam aqui dentro
                a, d = voa(i, t, V(-.45 + .25 * i, 3.5 + .28 * i, -2.8), (.35, .18, .3))
                mosquito(m, a, d, .75 * ease(9.2 + .1 * i, 9.5 + .1 * i, t) + .01, t, i)
    elif s == "deitou":
        deitado(m, t, "smile" if t < 12.6 else "blink", nod=.05)

    elif s == "escuro":
        deitado(m, t, "blink")
        a, d = voa(1, t, V(-.7, 3.3, -1.2), (.7, .3, .5))
        mosquito(m, a, d, 1.1, t, 1)
    elif s == "um":
        deitado(m, t, "blink")
        u = ease(14.0, 15.5, t)
        a = lerp(V(-.5, 3.5, -2.8), V(-.02, 3.0, -.75), u) + V(.1 * sin(9 * t), .08 * sin(13 * t), 0)
        mosquito(m, a, V(.25 - .4 * u, -.15, 1), 1.25, t, 1)
    elif s in ("tres", "acorda"):
        cara = "blink" if t < 16.3 else "squint" if s == "tres" else "surprised"
        h, H = deitado(m, t, cara, nod=.05, vira=.35 * sin(3 * t) if s == "acorda" else 0)
        for i in range(3):
            w = 3.1 * t + i * 2 * pi / 3
            a = h + V(.88 * cos(w), .48 + .13 * sin(2 * w), .15 + .55 * sin(w))
            mosquito(m, a, V(-sin(w), .1, .55 * cos(w)), .95, t, i)
    elif s == "ataque":
        h, H = deitado(m, t, "surprised", nod=-.15)
        for i in range(10):
            f = i * 2.39996
            u = ease(18.45 + .03 * i, 19.55, t)
            r = lerp(1.75, .72, u)
            a = h + V(r * cos(f + .9 * t), lerp(1.7 + .3 * sin(i), .45 + .2 * sin(i), u), .55 + .8 * r * sin(f + .9 * t))
            mosquito(m, a, h + V(0, 0, .3) - a, 1.05, t, i)

    # ---- de manha
    elif s == "correu":
        h, H = walk(m, t - 19.4, homem, V(-1.5, 0, 5.2), pi + .10, stride=.95, cadence=3.7, running=True,
                    expression="surprised", id="corre")
        touca(m, h, H, t, 6)
    elif s in ("fechada", "deixou"):
        bate = .05 * sin(11 * t)
        perto = s == "deixou"
        h, H = pose(m, t, homem, V(JX + (1.55 if perto else 0), 0, -2.7), yaw=pi - (0 if perto else .7), lean=.10,
                    turn=.95 if perto else turn(t, 21.7, 22.1, -.75, -1.35), nod=.03,
                    hands=[V(JX + .5, 2.5 + bate, JZ + .3), V(JX - .5, 2.5 - bate, JZ + .3)] if not perto
                    else [None, V(JX + .28, JY - .18, JZ + .42)],
                    expression="surprised" if not perto or t > 23.9 else "squint", id="manha")
        touca(m, h, H, t, 6)

    elif s == "cara":
        h, H = pose(m, t, homem, V(-1.7, 0, .3), yaw=pi + .15, lean=.04, turn=-.12 + .35 * gesture(t, 23.9, 24.8),
                    nod=.05, expression="squint" if t < 24.35 else "surprised", id="cara")
        touca(m, h, H, t, 5)

    # ---- a explicacao
    elif s in ("panela", "tampa"):
        o = V(PX, 1.08, 0)
        m.shape(o, [.01, 1.0, 1.08, 1.08, 1.13, 1.13, 1.0, 1.0, .01], [0, 0, .08, 1.15, 1.17, 1.22, 1.22, .10, .08], 97, 0, eye3, 48)
        for d in (-1, 1):
            m.rod(o + V(1.08 * d, .85, -.2), o + V(1.36 * d, .85, -.2), .06, 92)
            m.rod(o + V(1.08 * d, .85, .2), o + V(1.36 * d, .85, .2), .06, 92)
            m.rod(o + V(1.36 * d, .85, -.24), o + V(1.36 * d, .85, .24), .075, 92)
        cai = ease(26.15, 26.56, t)
        pulo = 0
        if s == "tampa":
            for q in (26.95, 27.35, 27.75):
                pulo = max(pulo, .30 * sin(pi * min(1, max(0, (t - q) / .30))))
        topo = o + V(0, 1.24 + 2.0 * (1 - cai) + pulo, 0)
        R = roll(.25 * (1 - cai) + pulo * .7 * sin(23 * t))
        m.shape(topo, [1.17, 1.17, 1.05, .75, .35, .01], [0, .05, .16, .30, .38, .39], 101, 0, R, 48)
        m.shape(topo, [1.19, 1.19, 1.07, .77, .36, .01], [-.02, .07, .18, .32, .40, .41], 3, 0, R, 48)
        bola(m, topo + R @ V(0, .50, 0), .14, 92, R)
        for i in range(4):
            a, d = voa(i, t, o + V(0, 1.30 - 1.0 * cai, 0), (.62, .16, .5), 1.4)
            if s == "panela":
                mosquito(m, a, d, 1.05, t, i)
        if s == "tampa" and pulo > .05:     # espiam pela fresta
            for i in range(3):
                mosquito(m, o + V(-.6 + .6 * i, 1.24, .82), V(0, 0, 1), .7, t, i)
    elif s == "entrar":
        c = V(OX, 3.05, 0)
        janela(m, c, 95)
        # bate no vidro, escorrega
        u = t - 28.55
        if u < 0:
            a = c + V(.9 * -u * 1.4, .15, .45) + V(0, .5 * -u, 6 * -u * .8)
            mosquito(m, a, V(-.2, 0, -1), 1.6, t, 1)
        else:
            a = c + V(.05, .15 - 1.0 * ease(.1, .8, u) , .45)
            mosquito(m, a, V(.3, .55 + .3 * sin(20 * u) * max(0, 1 - 3 * u), -.8), 1.6, t, 1)
    elif s == "sair":
        for i in range(10):
            f = i * 2.39996
            bate = abs(sin(5.2 * t + f))
            a = V(JX + .82 * sin(f * 1.7), JY - .05 + 1.05 * cos(f * 2.3), JZ + .42 + .55 * bate)
            mosquito(m, a, V(.4 * sin(i), .2, -1), 1.0, t, i)

    # ---- o jantar
    elif s in ("jantar", "ele"):
        o = V(-1.4, 0, -1.2)
        cara = "neutral" if t < 32.0 else "surprised" if t < 33.5 else "sad"
        h, H = pose(m, t, homem, o, yaw=.12, turn=.35 * sin(2.6 * t) if s == "jantar" else .05,
                    nod=.02, expression=cara, id="fim")
        touca(m, h, H, t, 6)
        for i in range(10):
            w = pi * (1.24 * i / 9 - .12) + .10 * sin(1.7 * t + i)
            q = 1.42 + .16 * (-1) ** i + .06 * sin(8 * t + 2 * i)
            a = o + V(.93 * q * cos(w), 2.75 + 1.12 * q * sin(w), -.15 - .4 * sin(w))
            mosquito(m, a, V(-.75 * cos(w), -.25, 1), .82, t, i, .75)


cues = [(.45, "click"), (3.0, "pass"), (3.95, "chime"), (3.95, "chime")]
cues += [(5.1 + .4 * j, "click") for j in range(3)] * 2
cues += [(7.80, "crack"), (9.15, "thump"), (9.15, "thump"), (10.9, "click"), (10.9, "click"), (10.9, "click")]
cues += [(13.36, "click")] * 3 + [(14.7, "pass"), (18.5, "pass"), (18.5, "pass"), (19.5, "thump"), (19.5, "thump")]
cues += [(19.62 + j / 3.7, "step") for j in range(5)] * 3
cues += [(26.56, "thump")] * 3 + [(26.95, "crack"), (27.35, "crack"), (27.75, "crack")]
cues += [(28.55, "thump")] * 3 + [(29.5 + .3 * j, "click") for j in range(6)] * 2
cues += [(32.45, "chime")] * 2 + [(33.4, "thump")] * 2

scene = Scene(length=FIM, shots=shots, world=world, animate=animate, cast=(homem,),
              cues=sorted(cues), music=.8, signs=("", "23:00", "06:00"), shader=SHADER)
