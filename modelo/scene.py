"""Cena modelo: 11 segundos, seis planos, um boneco, uma laranja.

Funcionando e sem neve. Copie para a pasta da sua historia e troque o boneco,
o mundo e o que acontece. O boneco e a historia finais tem que ser SEUS.
"""

from math import sin, cos, pi
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.animation import walk, gesture, turn
from engine.characters.presets import CharacterSpec
from engine.core import V


CAMPO, TRONCO, COPA, MATO, PEDRA = 75, 22, 23, 75, 25


class SemNeve:
    """Repassa o desenho pro mesh de verdade, trocando a neve (24) por outro
    material e jogando fora os pingentes de gelo (73). Vale pra qualquer peca
    pronta do motor: casa, ponte, torre, sino, lanterna."""

    ONDE = {"add": 1, "ball": 2, "box": 2, "rod": 3, "shape": 3}
    GELO = {73}

    def __init__(self, m, troca):
        self._m, self._troca = m, troca

    def __getattr__(self, nome):
        alvo = getattr(self._m, nome)
        if nome not in self.ONDE:
            return alvo
        pos = self.ONDE[nome]

        def desenha(*a, **kw):
            if len(a) > pos:
                if a[pos] in self.GELO:
                    return None
                if a[pos] == 24:
                    a = a[:pos] + (self._troca,) + a[pos + 1:]
            return alvo(*a, **kw)

        return desenha


def campo(m, x, z, altura):
    """O chao do motor e neve (material 20). Este e verde."""
    x, z = np.meshgrid(x, z)
    q = np.stack((x, np.broadcast_to(altura(x, z), x.shape), z), 2)
    m.add(q, CAMPO)


def arvore(m, o, h, fase=0.0):
    """Arvore de verao: tronco e copa, nenhuma camada branca por cima."""
    m.rod(o - V(0, 0.7, 0), o + V(0, h * 0.74, 0), 0.034 * h, TRONCO, 0, 8)
    for j in range(3):
        f = j / 3
        r = h * (0.27 - 0.10 * f)
        m.ball(o + V(0.05 * h * sin(fase + j), h * (0.50 + 0.29 * f),
                     0.05 * h * cos(fase + j)),
               (r, r * 0.76, r), COPA, 0, n=16, m=12)


def moita(m, o, r):
    m.ball(o + V(0, r * 0.4, 0), (r, r * 0.62, r), MATO, 0, n=11, m=8)


# ---------------------------------------------------------------- personagem
# Troque aqui: penteado, pele, camiseta, faixa e cabelo.
boneco = CharacterSpec(
    "Modelo", "swept",
    skin="#e8b58a", body="#1d7a8c", clothes="#f2b134", hair="#5b3420",
    ratio=1.06, band=(1.02, 1.10),
)

# ------------------------------------------------- trajetoria, medida no walk
# walk(m, t, spec, origin, yaw, stride, cadence): o 5o argumento e o ANGULO.
# A posicao anda assim:  origem + frente * (t * cadence) * stride
YAW, STRIDE, CADENCE = 1.1, 0.81, 2.2
ORIG = np.array([-3.55, 0.0, 0.0])
FRENTE = np.array([sin(YAW), 0.0, cos(YAW)])
VEL = CADENCE * STRIDE           # 1,782 por segundo
FREIO_EM, FREIO_DUR = 4.40, 1.30  # comeca a parar em "parou" (4,75)


def relogio(t):
    dt = min(FREIO_DUR, max(0.0, t - FREIO_EM))
    return min(t, FREIO_EM) + dt - (0.5 / FREIO_DUR) * dt**2


def onde(t):
    """Onde o boneco esta no instante t."""
    return ORIG + FRENTE * VEL * relogio(t)


def camera(t, dist, giro, alt):
    """Camera a `dist` do boneco, `giro` radianos fora da frente dele."""
    p = onde(t)
    a = YAW + giro
    return (
        round(float(p[0] + sin(a) * dist), 3),
        round(alt, 3),
        round(float(p[2] + cos(a) * dist), 3),
    )


def mira(t, alt):
    p = onde(t)
    return (round(float(p[0]), 3), round(alt, 3), round(float(p[2]), 3))


# ------------------------------------------------------------------- mundo
def livre(x, z, r):
    """Falso se a copa da arvore fica em cima da camera ou na frente dele."""
    q = np.array([x, z])
    for _, ini, fim, dist, giro, alt, _, _ in PLANOS:
        for k in range(7):
            tt = ini + (fim - ini) * k / 6
            c, a = camera(tt, dist, giro, alt), mira(tt, 0)
            c, a = np.array([c[0], c[2]]), np.array([a[0], a[2]])
            u = min(1.0, max(-.25, float((q - c) @ (a - c)) / float((a - c) @ (a - c))))
            if np.linalg.norm(q - (c + u * (a - c))) < r + .5:
                return False
    return True


def world(m):
    seco = SemNeve(m, PEDRA)
    campo(
        m,
        np.linspace(-70, 70, 100),
        np.linspace(-65, 45, 95),
        lambda x, z: np.maximum(-z - 3, 0) * (0.15 + 0.07 * np.sin(x * 0.48 + z * 0.2)),
    )
    rng = np.random.default_rng(7)
    for i in range(70):
        x, z = rng.uniform(-24, 20), rng.uniform(-21, -5)
        h = rng.uniform(4, 13)
        if livre(x, z, .3 * h):
            arvore(m, V(x, -0.1, z), h, i)
    for i, (x, z, h) in enumerate(
        [(-6, -1, 6), (-3, -4, 4), (1, -3, 6), (5, -1, 7), (8, 1, 6), (-6, 4, 4)]
    ):
        if not livre(x, z, .3 * h):
            continue
        arvore(m, V(x, 0, z), h, i)
        moita(m, V(x, 0.05, z), 0.55)


LUZ = dict(light="dawn", shadow=((0, 0, 0), 17))

# ------------------------------------------- seis planos, troca a cada ~1,8 s
# (inicio, fim, distancia, giro, altura da camera, altura da mira, fov)
PLANOS = [
    ("subida",     0.00, 1.80, 9.0,  0.30, 3.2, 1.7, 46),  # geral, ele pequeno
    ("vista",      1.80, 3.45, 6.2, -0.55, 2.4, 1.9, 42),  # tres quartos
    ("parada",     3.45, 5.25, 6.6,  0.70, 2.4, 1.8, 38),  # medio, outro lado
    ("pra-cima",   5.25, 7.15, 5.3,  0.10, 1.2, 2.4, 42),  # camera baixa
    ("a-montanha", 7.15, 8.95, 5.4, -0.40, 3.0, 2.6, 45),  # a laranja cai
    ("reacao",     8.95, 11.0, 6.4,  0.25, 2.75, 2.0, 42),  # close no rosto
]

shots = []
for nome, ini, fim, dist, giro, alt, alvo_y, fov in PLANOS:
    meio = (ini + fim) / 2
    chaves = []
    for k, tt in enumerate((ini, meio, fim)):
        # a camera se aproxima um pouco ao longo do plano, pra nunca ficar parada
        d = dist * (1.0 - 0.06 * k)
        chaves.append((round(tt, 2), camera(tt, d, giro, alt), mira(tt, alvo_y), fov))
    shots.append(Shot(nome, round(ini, 2), chaves, sd=0.30, **LUZ))


# ------------------------------------------------------------------ animacao
QUEDA_INI, QUEDA_FIM = 7.50, 8.50


def make(hero):
    def animate(m, t):
        olhar = gesture(t, 5.54, 8.6)   # "olhou pra cima"
        baque = gesture(t, 8.08, 8.6)   # a laranja chega
        face = (
            "blink" if 1.10 < t < 1.24 or 8.10 < t < 8.50
            else "surprised" if 5.40 < t
            else "smile"
        )
        h, H = walk(
            m, relogio(t), hero, V(*ORIG), YAW,
            stride=STRIDE, cadence=CADENCE,
            turn=turn(t, 1.4, 3.1, -0.17, -0.55),
            nod=0.05 * sin(6 * t) - 0.52 * olhar + 0.45 * baque,
            wave=gesture(t, 9.6, 10.9),
            expression=face,
        )
        cap = h + H @ V(0, 0.46, 0)

        # a laranja cai na cabeca dele e quica pra frente
        pq = onde(QUEDA_FIM)
        frente = V(sin(YAW), 0, cos(YAW))
        def laranja(p, r):
            m.ball(p, r, 61, n=22, m=16)
            m.rod(p + V(0, r * .9, 0), p + V(.03, r * 1.3, 0), .035, TRONCO)
            m.ball(p + V(.12, r * 1.22, 0), (.17, .035, .09), COPA)
        topo = V(float(pq[0]), 3.62, float(pq[2]))
        if QUEDA_INI <= t < QUEDA_FIM:
            u = QUEDA_FIM - t
            laranja(topo + V(0, 7 * u * u + 2 * u, 0), .42)
        elif t >= QUEDA_FIM:
            u = t - QUEDA_FIM
            y = 3.62 + 3.0 * u - 5.5 * u * u
            chao = .42
            if y < chao:                                  # quica no chao
                w = u - 1.09
                y = chao + abs(sin(4.2 * w)) * .8 * max(0, 1 - w)
            laranja(V(topo[0], y, topo[2]) + frente * .2 * u + V(cos(YAW), 0, -sin(YAW)) * 2.6 * u, .42)
            m.air.powder(topo, u * 1.8, .8)
        # e depois vem o resto do pe
        rng = np.random.default_rng(5)
        for k in range(16):
            cai = 9.15 + .11 * k
            a, d = YAW + .25 + pi + rng.uniform(-1.9, 1.9), rng.uniform(.9, 2.8)
            p = V(topo[0] + d * sin(a), .3, topo[2] + d * cos(a))
            u = cai - t
            if 0 < u < 1:
                laranja(p + V(0, 8 * u * u + 2 * u, 0), .3)
            elif u <= 0:
                laranja(p + V(0, abs(sin(7 * u)) * .5 * max(0, 1 + 1.6 * u), 0), .3)

    return Scene(
        length=11,
        shots=shots,
        world=world,
        cast=(hero,),
        animate=animate,
        cues=sorted([(j / 2.2, "step") for j in range(11)] * 3
        + [(7.7, "pass")] * 3 + [(8.5, "thump")] * 3 + [(8.5, "crack")]
        + [(9.15 + .11 * k, "thump") for k in range(16)] + [(8.95, "chime")] * 2),
        music=0.9,
    )


scene = make(boneco)
