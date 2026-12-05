#!/usr/bin/env python3
"""
Motor de mercados — Parleys Método v5.0 (27/sep/2026)

De dos numeros (goles esperados de cada equipo) saca TODOS los mercados de una
sola distribucion: Poisson con correccion Dixon-Coles (rho). Asi los mercados
son coherentes entre si por construccion.

v5 — SE APUESTA POR VALOR, NO POR PROBABILIDAD (L35):
  1. EL MERCADO MANDA. Las cuotas de Pinnacle sin margen (metodo power, que
     corrige el sesgo favorito-longshot) se convierten en "los xG de la casa"
     y de ahi salen todos los mercados. El modelo propio ya no se mezcla: es
     una alarma (si se aparta >8 pp, buscar la noticia). Solo con noticia
     verificada que el mercado aun no descuenta (--noticia) pesa 50%.
  2. VALOR: EV = prob_justa x cuota_Draftea - 1. Sencillo con EV >= +3%
     (Liga MX +5%) y prob >= 50%. La "minima en Draftea" es (1+EV_min)/prob,
     con piso 1.30.
  3. PAGO ANTICIPADO de Draftea (Moneyline de futbol prepartido, sin empate):
     se cobra si el equipo llega a +2 goles (P.A.) o +1 (P.A.(1)) en algun
     momento, aunque luego no gane. p_pago_anticipado() calcula ese extra.
  4. PARLEY DE VALOR: 2-3 patas de partidos distintos, cada pata con EV propio
     >= +2%, EV del parley >= +5%, paga >= 1.80 y prob >= 33%, stake Kelly/4 tope 1%.
  5. L2 sigue: en grande-vs-chico los mercados de goles salen BIMODAL.

v5.1 — DOS CASAS (L36): el apostador apuesta en Draftea y en Caliente.
  6. --comparar: precio justo de Pinnacle contra las dos casas; la apuesta va
     a la que paga mas (line shopping) y se ve el margen de cada una.
  7. Pago Anticipado: P.A. de 2 goles en las DOS casas (Caliente: "Resultado
     Final", sin momios mejorados ni cashout); P.A.(1) de 1 gol SOLO Draftea.
  8. --combo: probabilidad conjunta de dos o mas mercados del mismo partido
     ("Crea tu apuesta") con la matriz de marcadores, para ver si su cuota vale.

v6 — PLAN DE BANK (L38): banco inicial $1,000, meta duplicarlo. Dos parleys al dia:
  🅰 seguro (combinada >= 55%) y 🅱 rendimiento (33-55%). El stake sale del valor:
  FUERTE 10% del banco (prob >= 55% y EV >= +10%) · NORMAL 3% (EV >= +5%) · si no, 0.
  Freno: con el banco abajo de 70% del inicial, el FUERTE baja a 5%. Tope 13% al dia.
  Ninguna pata entra sin alineacion/QB/abridor CONFIRMADO: sin eso es PRELIMINAR.
  --banco 1000 calcula los pesos; --dos arma el 🅰 y el 🅱 del dia.

Uso:
  python motor/poisson.py --cuotas 1.57 4.31 5.75 --ou25 1.60 2.28 --liga ligamx --local Leon --visita Juarez
  python motor/poisson.py 1.85 0.85 --cuotas 1.57 4.31 5.75 --noticia   (modelo al 50% por noticia)
  python motor/poisson.py 1.35 1.30 --liga ligamx                       (sin cuotas: todo pendiente)
  python motor/poisson.py --devig 1.55 2.54
  python motor/poisson.py --ev 0.62 1.75 --bank 5000
  python motor/poisson.py --parley "Leon-Juarez|Moneyline → Leon (P.A.)|0.63|1.72|ligamx" \\
                                   "Dolphins-Chiefs|Moneyline → Chiefs|0.85|1.24|nfl"
  python motor/poisson.py --armar  (mismas patas: arma los mejores parleys de 2-3)
  python motor/poisson.py --comparar "pinnacle:1.57,4.31,5.75" "draftea:1.55,4.05,5.40" \\
                          "caliente:1.60,3.90,5.20" --etiquetas "Leon,Empate,Juarez"
  python motor/poisson.py --cuotas 1.57 4.31 5.75 --ou25 1.60 2.28 --combo "1&over_1.5" --cuota-combo 1.95
  python motor/poisson.py --prueba
"""
import argparse
import math
import re
import sys
from itertools import combinations, product

# La consola de Windows no siempre es UTF-8: evita que los emojis rompan la salida.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

MAXG = 10

# ------------------------------------------------------------------ ligas
# media = goles por partido; rho = correccion de empates; umbral = a partir de
# aqui la apuesta se marca ⭐ "segura" (informativo: ya no decide nada);
# ev_min = valor minimo exigido; pa = Draftea ofrece Pago Anticipado.
# Cambiar un numero aqui exige 20+ partidos comparables (L9).
LIGAS = {
    "ligamx":        {"nombre": "Liga MX",           "media": 2.90, "rho": -0.05, "umbral": 0.78,
                      "ev_min": 0.05, "pa": True,
                      "nota": "Liga MX: valor minimo +5% (amanos, L22/L29) y max. 1 pata por parley (L23)."},
    "betplay":       {"nombre": "Liga BetPlay",      "media": 2.30, "rho": -0.06, "umbral": 0.75,
                      "ev_min": 0.03, "pa": False,
                      "nota": "Liga de empates: el valor esta en el Under (L6)."},
    "mls":           {"nombre": "MLS",               "media": 3.00, "rho": -0.03, "umbral": 0.75,
                      "ev_min": 0.03, "pa": True, "nota": ""},
    "champions_fem": {"nombre": "Champions Femenil", "media": 3.00, "rho": -0.03, "umbral": 0.75,
                      "ev_min": 0.03, "pa": False,
                      "nota": "J1 2026: 2.2 y 4.0 goles/partido en dos dias. Muestra chica: no mover (L9)."},
    "europa":        {"nombre": "Liga europea",      "media": 2.75, "rho": -0.04, "umbral": 0.75,
                      "ev_min": 0.03, "pa": True, "nota": ""},
    "brasil":        {"nombre": "Brasileirao",       "media": 2.60, "rho": -0.04, "umbral": 0.75,
                      "ev_min": 0.03, "pa": True, "nota": "Media generica (sin 20+ partidos propios, L9)."},
    "argentina":     {"nombre": "Liga Argentina",    "media": 2.60, "rho": -0.04, "umbral": 0.75,
                      "ev_min": 0.03, "pa": True, "nota": "Media generica (sin 20+ partidos propios, L9)."},
    "amistoso":      {"nombre": "Amistoso",          "media": 2.50, "rho": -0.02, "umbral": 0.75,
                      "ev_min": 0.03, "pa": False,
                      "nota": "Techo 55% para el ganador. Comprimir xG 30% hacia 1.25."},
    "default":       {"nombre": "Otra",              "media": 2.60, "rho": -0.04, "umbral": 0.75,
                      "ev_min": 0.03, "pa": False, "nota": ""},
}
LOCALIA = (1.15, 0.87)           # multiplicadores local / visita
CUOTA_PISO = 1.30                # sencillos: nada que pague menos de 1.30 (L8)
EV_MIN = 0.03                    # sencillo: +3% sobre el precio justo (Liga MX: su ev_min)
EV_MIN_PATA = 0.02               # cada pata de parley con valor propio (L35)
EV_MIN_PARLEY = 0.05             # colchon por error de estimacion
PROB_PISO = 0.50                 # sencillos: al menos volado a favor
PROB_PISO_PATA = 0.55
CUOTA_PARLEY = (1.80, 3.00)      # paga al menos 1.80; prob >= 1/3.00 (riesgo acotado, L34)
MAX_PATAS = 2                    # L40: los de 3 patas van 1/2 (prometido 76%); el margen y el error se multiplican
# L40 (regla 3.1: 3+ fallos en el mismo mercado -> se ajusta ese mercado): en MLS el
# Moneyline con P.A.(1) va 1 de 4 como pata de parley (cierre de temporada, rotaciones).
# Queda fuera de parleys hasta juntar 20 casos; como sencillo sigue permitido.
VETADOS_PARLEY = (("mls", "P.A.(1)"),)
KELLY_FRAC = 0.25
STAKE_MAX = 0.02
STAKE_MAX_PARLEY = 0.01          # (v5) ya no se usa: v6 decide el stake por niveles
# v6 (L38): niveles de stake del plan de bank. Simulado 20,000 veces a 60 dias:
# 10% fijo solo conviene con ventaja grande; con +3% de ventaja hunde la mediana.
NIVELES = (("FUERTE", 0.55, 0.10, 0.10),   # nombre, prob minima, EV minimo, stake
           ("BUENO", 1 / 3, 0.05, 0.05),
           # L41: el apostador quiere apostar todos los dias. Sin valor claro se apuesta
           # poco para no frenar el banco; con EV peor que -5% se busca otra pata.
           ("CHICO", 0.30, 0.0, 0.03),
           ("MINIMO", 0.30, -0.05, 0.02))
FRENO = 0.70                     # banco < 70% del inicial: el FUERTE baja a la mitad
TOPE_DIA = 0.15                  # L41: hasta 4 parleys en dias buenos
DIVERGENCIA_MAX = 0.08           # alarma: modelo propio vs mercado
PESO_MERCADO = 1.0               # v5: el mercado manda (L35)
PESO_MERCADO_CON_NOTICIA = 0.50


def liga(clave):
    return LIGAS.get((clave or "default").lower(), LIGAS["default"])


# --------------------------------------------------------------- nucleo
def _pois(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(k)


def _tau(i, j, lh, la, rho):
    """Correccion Dixon-Coles para marcadores bajos."""
    if i == 0 and j == 0:
        return 1 - lh * la * rho
    if i == 0 and j == 1:
        return 1 + lh * rho
    if i == 1 and j == 0:
        return 1 + la * rho
    if i == 1 and j == 1:
        return 1 - rho
    return 1.0


def matrix(lh, la, rho=-0.04):
    ph = [_pois(k, lh) for k in range(MAXG + 1)]
    pa = [_pois(k, la) for k in range(MAXG + 1)]
    m = {(i, j): ph[i] * pa[j] * _tau(i, j, lh, la, rho)
         for i, j in product(range(MAXG + 1), repeat=2)}
    tot = sum(m.values())
    return {k: v / tot for k, v in m.items()}


def mezclar(m1, m2, w1):
    """Mezcla dos distribuciones de marcador. Sigue siendo una distribucion
    valida, asi que todos los mercados derivados siguen siendo coherentes."""
    return {k: w1 * m1[k] + (1 - w1) * m2[k] for k in m1}


def markets_desde_matrix(m):
    P = lambda f: sum(p for (i, j), p in m.items() if f(i, j))  # noqa: E731
    home, draw, away = P(lambda i, j: i > j), P(lambda i, j: i == j), P(lambda i, j: i < j)
    out = {
        "1": home, "X": draw, "2": away,
        "1X": home + draw, "12": home + away, "X2": draw + away,
        "AH_local_-1.5": P(lambda i, j: i - j >= 2),
        "AH_visita_-1.5": P(lambda i, j: j - i >= 2),
        "DNB_local": home / (home + away),
        "DNB_visita": away / (home + away),
        "BTTS_si": P(lambda i, j: i >= 1 and j >= 1),
        "impar": P(lambda i, j: (i + j) % 2 == 1),
        "par": P(lambda i, j: (i + j) % 2 == 0),
    }
    out["BTTS_no"] = 1 - out["BTTS_si"]
    for line in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5):
        out[f"over_{line}"] = P(lambda i, j, L=line: i + j > L)
        out[f"under_{line}"] = 1 - out[f"over_{line}"]
    for line in (0.5, 1.5, 2.5):
        out[f"local_over_{line}"] = P(lambda i, j, L=line: i > L)
        out[f"visita_over_{line}"] = P(lambda i, j, L=line: j > L)
        out[f"local_under_{line}"] = 1 - out[f"local_over_{line}"]
        out[f"visita_under_{line}"] = 1 - out[f"visita_over_{line}"]
    out["xg_local"] = sum(i * p for (i, _), p in m.items())
    out["xg_visita"] = sum(j * p for (_, j), p in m.items())
    out["_exactos"] = sorted(m.items(), key=lambda kv: -kv[1])[:8]
    return out


def markets(lh, la, rho=-0.04):
    """Compatibilidad con v2/v3 (lo usa el bot)."""
    out = markets_desde_matrix(matrix(lh, la, rho))
    out.update({"lambda_local": lh, "lambda_visita": la, "goles_esperados_total": lh + la,
                "AH_local_-0.5": out["1"], "AH_visita_-0.5": out["2"],
                "local_gana_a_cero": sum(p for (i, j), p in matrix(lh, la, rho).items() if i > j and j == 0),
                "visita_gana_a_cero": sum(p for (i, j), p in matrix(lh, la, rho).items() if j > i and i == 0)})
    return out


# ----------------------------------------------------- xG de un partido
def xg_desde_fuerzas(ataque_l, defensa_v, ataque_v, defensa_l, clave_liga="default"):
    """xG_local = (media/2) x ataque_local x defensa_visita x 1.15 (y espejo x 0.87)."""
    media = liga(clave_liga)["media"]
    return (media / 2 * ataque_l * defensa_v * LOCALIA[0],
            media / 2 * ataque_v * defensa_l * LOCALIA[1])


def regresar_a_media(xg_equipo, partidos, clave_liga="default"):
    """Con menos de 12 partidos: 0.65 x dato propio + 0.35 x media de la liga."""
    if partidos >= 12:
        return xg_equipo
    return 0.65 * xg_equipo + 0.35 * liga(clave_liga)["media"] / 2


# ------------------------------------------------------------- mercado
def devig(odds, metodo="power"):
    """Quita el margen de la casa. Devuelve (probs justas, margen).
    power (por defecto): p_i = (1/o_i)^k con k tal que sumen 1. Carga mas margen
    en el no favorito, como lo reparten las casas de verdad, y no infla al
    favorito como el multiplicativo (sesgo favorito-longshot)."""
    raw = [1 / o for o in odds]
    s = sum(raw)
    if metodo == "multiplicativo" or abs(s - 1) < 1e-9:
        return [r / s for r in raw], s - 1
    lo, hi = 0.2, 5.0
    for _ in range(80):
        k = (lo + hi) / 2
        if sum(r ** k for r in raw) > 1:
            lo = k
        else:
            hi = k
    p = [r ** ((lo + hi) / 2) for r in raw]
    t = sum(p)
    return [x / t for x in p], s - 1


def xg_del_mercado(p1, px, p2, p_over25=None, rho=-0.04, media=2.6):
    """Busca los dos xG que reproducen las probabilidades justas de la casa.
    Sin linea de goles, la media de la liga entra como ancla suave."""
    def error(lh, la):
        r = markets_desde_matrix(matrix(lh, la, rho))
        e = (r["1"] - p1) ** 2 + (r["X"] - px) ** 2 + (r["2"] - p2) ** 2
        if p_over25 is not None:
            e += (r["over_2.5"] - p_over25) ** 2
        else:
            e += 0.002 * (lh + la - media) ** 2
        return e

    best = min(((error(a / 10, b / 10), a / 10, b / 10)
                for a in range(2, 46) for b in range(2, 46)))
    _, lh, la = best
    fino = min(((error(lh + a / 100, la + b / 100), lh + a / 100, la + b / 100)
                for a in range(-10, 11) for b in range(-10, 11)
                if lh + a / 100 > 0.05 and la + b / 100 > 0.05))
    return fino[1], fino[2]


def hibrido(xg_l, xg_v, cuotas_1x2, cuotas_ou25=None, clave_liga="default",
            rho=None, noticia=False, peso_mercado=None):
    """v5: el mercado manda. Con xg_l=None es solo mercado. El modelo propio solo
    pesa (50%) con noticia verificada que el mercado aun no descuenta; si no, se
    calcula para la alarma de divergencia. Devuelve (mercados_finales, diagnostico)."""
    lg = liga(clave_liga)
    rho = lg["rho"] if rho is None else rho
    (p1, px, p2), margen = devig(cuotas_1x2)
    p_o25, margen_ou = None, None
    if cuotas_ou25:
        (p_o25, _), margen_ou = devig(cuotas_ou25)

    lh_m, la_m = xg_del_mercado(p1, px, p2, p_o25, rho, lg["media"])
    m_mercado = matrix(lh_m, la_m, rho)
    r_mod, div = None, None
    if xg_l is not None:
        r_mod = markets_desde_matrix(matrix(xg_l, xg_v, rho))
        div = max(abs(r_mod["1"] - p1), abs(r_mod["X"] - px), abs(r_mod["2"] - p2))
    if peso_mercado is None:
        peso_mercado = PESO_MERCADO_CON_NOTICIA if (noticia and r_mod) else PESO_MERCADO
    if r_mod is None or peso_mercado >= 1:
        m, xg_final = m_mercado, (lh_m, la_m)
    else:
        m = mezclar(m_mercado, matrix(xg_l, xg_v, rho), peso_mercado)
        xg_final = (peso_mercado * lh_m + (1 - peso_mercado) * xg_l,
                    peso_mercado * la_m + (1 - peso_mercado) * xg_v)

    final = markets_desde_matrix(m)
    diag = {
        "margen_1x2": margen, "margen_ou": margen_ou,
        "mercado_1x2": (p1, px, p2), "mercado_over25": p_o25,
        "xg_mercado": (lh_m, la_m), "xg_modelo": (xg_l, xg_v), "xg_final": xg_final,
        "modelo_1x2": (r_mod["1"], r_mod["X"], r_mod["2"]) if r_mod else None,
        "divergencia": div, "peso_mercado": peso_mercado, "noticia": noticia,
    }
    return final, diag


# ------------------------------------------------------ filtros el apostador
def cuota_minima(p, ev_min=EV_MIN, piso=CUOTA_PISO):
    """Lo minimo que Draftea debe pagar para que haya valor: (1 + EV_min) / p."""
    return max(piso, (1 + ev_min) / p)


def semaforo(p, ev_min=EV_MIN, cuota_ofrecida=None):
    """Con la cuota de Draftea: 🟢 valor >= EV_min · 🟡 valor chico · 🔴 sin valor.
    Sin cuota: 🟡 (entra solo si Draftea paga la minima). Bajo 50%: 🔴."""
    if p < PROB_PISO:
        return "🔴"
    if cuota_ofrecida is None:
        return "🟡"
    ev_ = p * cuota_ofrecida - 1
    return "🟢" if ev_ >= ev_min and cuota_ofrecida >= CUOTA_PISO else "🟡" if ev_ >= 0 else "🔴"


def es_grande_vs_chico(xg_l, xg_v):
    alto, bajo = max(xg_l, xg_v), min(xg_l, xg_v)
    return alto - bajo >= 1.2 or (bajo > 0 and alto / bajo >= 2.5)


def p_pago_anticipado(lh, la, ventaja=2, nmax=30):
    """P(cobrar el Moneyline del LOCAL con el Pago Anticipado de Draftea): gana,
    o llega a +`ventaja` goles en algun momento. Para la visita, invertir lh y la.
    Goles como procesos Poisson independientes: el total es Poisson(lh+la) y cada
    gol es del local con prob lh/(lh+la). Con ventaja enorme da P(gana).
    ponytail: tasa constante, sin efecto marcador (el que gana se repliega). Las
    remontadas reales son algo mas frecuentes, asi que el extra es un piso."""
    tot = lh + la
    q = lh / tot
    dist, absorbido, res, pn = {0: 1.0}, 0.0, 0.0, math.exp(-tot)
    for n in range(nmax + 1):
        res += pn * (absorbido + sum(p for d, p in dist.items() if d > 0))
        nuevo = {}
        for d, p in dist.items():
            for paso, w in ((1, q), (-1, 1 - q)):
                if d + paso >= ventaja:
                    absorbido += p * w
                else:
                    nuevo[d + paso] = nuevo.get(d + paso, 0) + p * w
        dist, pn = nuevo, pn * tot / (n + 1)
    return res


def pa_extra(lh, la, ventaja=2):
    """Probabilidad que el Pago Anticipado suma sobre ganar (se suma a la P(gana) del mercado)."""
    return p_pago_anticipado(lh, la, ventaja) - p_pago_anticipado(lh, la, 99)


def mercados_draftea(r, local="Local", visita="Visita"):
    """(nombre tal cual en Draftea: "Mercado → Selección", clave, tipo).
    Fuente: draftea.mx/page/reglas-de-apuestas-futbol y help.draftea.com."""
    return [
        (f"Moneyline → {local}", "1", "resultado"),
        ("Moneyline → Empate", "X", "resultado"),
        (f"Moneyline → {visita}", "2", "resultado"),
        (f"Doble Oportunidad → 1X ({local} o Empate)", "1X", "resultado"),
        (f"Doble Oportunidad → X2 (Empate o {visita})", "X2", "resultado"),
        (f"Doble Oportunidad → 12 ({local} o {visita})", "12", "resultado"),
        (f"Spread → {local} -1.5", "AH_local_-1.5", "goles"),
        (f"Spread → {visita} -1.5", "AH_visita_-1.5", "goles"),
        ("Total de Goles → Over 1.5", "over_1.5", "goles"),
        ("Total de Goles → Over 2.5", "over_2.5", "goles"),
        ("Total de Goles → Under 2.5", "under_2.5", "goles"),
        ("Total de Goles → Under 3.5", "under_3.5", "goles"),
        ("Ambos anotan → Sí", "BTTS_si", "goles"),
        ("Ambos anotan → No", "BTTS_no", "goles"),
        (f"Total de Goles {local} → Over 0.5", "local_over_0.5", "goles"),
        (f"Total de Goles {visita} → Over 0.5", "visita_over_0.5", "goles"),
        (f"Total de Goles {local} → Over 1.5", "local_over_1.5", "goles"),
        (f"Total de Goles {visita} → Over 1.5", "visita_over_1.5", "goles"),
        (f"Total de Goles {local} → Under 1.5", "local_under_1.5", "goles"),
        (f"Total de Goles {visita} → Under 1.5", "visita_under_1.5", "goles"),
    ]


# En Caliente los mismos mercados se llaman distinto (reglas de caliente.mx).
EQUIVALENCIAS_CALIENTE = ("Moneyline = Resultado Final · Over/Under = Más de/Menos de · "
                          "Ambos anotan = Ambos Equipos Anotan · Spread = Hándicap")


def pred(clave):
    """Condicion sobre el marcador (i local, j visita) de un mercado del motor.
    Sirve para la probabilidad conjunta de un combo del mismo partido."""
    fijos = {"1": lambda i, j: i > j, "X": lambda i, j: i == j, "2": lambda i, j: i < j,
             "1X": lambda i, j: i >= j, "X2": lambda i, j: i <= j, "12": lambda i, j: i != j,
             "BTTS_si": lambda i, j: i >= 1 and j >= 1, "BTTS_no": lambda i, j: i == 0 or j == 0}
    if clave in fijos:
        return fijos[clave]
    m = re.fullmatch(r"(local_|visita_)?(over|under)_(\d+(?:\.\d+)?)", clave)
    if not m:
        raise ValueError(f"mercado desconocido para combo: {clave}")
    quien, lado, linea = m.group(1), m.group(2), float(m.group(3))
    goles = (lambda i, j: i) if quien == "local_" else (lambda i, j: j) if quien == "visita_" else (lambda i, j: i + j)
    return (lambda i, j: goles(i, j) > linea) if lado == "over" else (lambda i, j: goles(i, j) < linea)


def prob_combo(m, claves):
    """P(todas las condiciones a la vez) sobre la matriz, y el producto como si fueran independientes."""
    ps = [pred(c) for c in claves]
    conjunta = sum(p for (i, j), p in m.items() if all(f(i, j) for f in ps))
    indep = math.prod(sum(p for (i, j), p in m.items() if f(i, j)) for f in ps)
    return conjunta, indep


def comparar(casas, etiquetas=None, probs=None):
    """casas: {nombre: [cuotas]} con la misma lista de resultados. La primera con
    'pinnacle' da la probabilidad justa (salvo que se pasen `probs`). Devuelve por
    resultado el EV en cada casa y la mejor, y el margen de cada casa."""
    if probs is None:
        ref = next(k for k in casas if k.lower() == "pinnacle")
        probs, _ = devig(casas[ref])
    margenes = {c: sum(1 / o for o in cs) - 1 for c, cs in casas.items()}
    filas = []
    for k, p in enumerate(probs):
        evs = {c: p * cs[k] - 1 for c, cs in casas.items() if c.lower() != "pinnacle"}
        mejor = max(evs, key=evs.get) if evs else None
        filas.append({"resultado": (etiquetas or [])[k] if etiquetas and k < len(etiquetas) else f"#{k+1}",
                      "prob": p, "justa": 1 / p, "evs": evs, "mejor": mejor})
    return filas, margenes


def lista_filtrada(r, clave_liga, xg_l, xg_v, local="Local", visita="Visita", amistoso=False):
    """Tabla de precios: cada mercado con prob >= 50%, su cuota justa y la minima
    que debe pagar Draftea para tener valor. ⭐ = pasa el umbral "seguro" de la liga."""
    lg = liga(clave_liga)
    bimodal = es_grande_vs_chico(xg_l, xg_v)
    salida = []
    for nombre, clave, tipo in mercados_draftea(r, local, visita):
        p = r[clave]
        if amistoso and clave in ("1", "2"):
            p = min(p, 0.55)
        if p < PROB_PISO:
            continue
        nota = "BIMODAL (L2): grande vs chico, no se apuesta la linea de goles" if bimodal and tipo == "goles" else ""
        salida.append({"mercado": nombre, "clave": clave, "tipo": tipo, "prob": p,
                       "justa": 1 / p, "minima": cuota_minima(p, lg["ev_min"]),
                       "segura": p >= lg["umbral"], "semaforo": "🔴" if nota else "🟡",
                       "entra": not nota, "nota": nota})
    return sorted(salida, key=lambda x: -x["prob"])


# ---------------------------------------------------------------- parley
def evaluar_parley(patas):
    """patas: dicts con evento, mercado, prob (justa, de Pinnacle), cuota (de
    Draftea, o None si aun no hay captura) y liga.
    EV del parley = prod(p_i * cuota_i) - 1: el valor Y el margen se multiplican,
    asi que una pata sin valor propio hunde el parley (L34, L35)."""
    problemas = []
    if not 2 <= len(patas) <= MAX_PATAS:
        problemas.append(f"Un parley de valor lleva de 2 a {MAX_PATAS} patas (L34).")
    if len({p["evento"] for p in patas}) < len(patas):
        problemas.append("Dos patas del mismo partido (L7): la casa cobra la correlacion.")
    if sum(1 for p in patas if (p.get("liga") or "").lower() == "ligamx") > 1:
        problemas.append("Mas de una pata de Liga MX (L23).")
    sin_confirmar = [p["mercado"] for p in patas if not p.get("confirmado")]
    for p in patas:
        if p["prob"] < PROB_PISO_PATA:
            problemas.append(f"'{p['mercado']}' tiene {p['prob']*100:.0f}%: bajo el {PROB_PISO_PATA*100:.0f}% por pata.")
        for liga_v, texto in VETADOS_PARLEY:
            if (p.get("liga") or "").lower() == liga_v and texto in p["mercado"]:
                problemas.append(f"'{p['mercado']}': {liga_v.upper()} con {texto} esta en revision (L40), no va en parley.")
        if p.get("cuota") and p["prob"] * p["cuota"] - 1 < EV_MIN_PATA:
            problemas.append(f"'{p['mercado']}' no tiene valor propio (EV {(p['prob']*p['cuota']-1)*100:+.1f}%).")
    prob = math.prod(p["prob"] for p in patas)
    # Riesgo acotado por la PROBABILIDAD (justa <= 3.00): si Draftea paga de mas
    # por valor, mejor; lo que no se acepta es un parley improbable.
    if prob < 1 / CUOTA_PARLEY[1]:
        problemas.append(f"Combinada {prob*100:.0f}%: demasiado improbable (justa {1/prob:.2f} > {CUOTA_PARLEY[1]:.2f}).")
    minima = max(CUOTA_PARLEY[0], (1 + EV_MIN_PARLEY) / prob)
    cuota = math.prod(p["cuota"] for p in patas) if all(p.get("cuota") for p in patas) else None
    ev_, stake = None, None
    if cuota:
        ev_ = prob * cuota - 1
        if ev_ < EV_MIN_PARLEY:
            problemas.append(f"EV del parley {ev_*100:+.1f}%: bajo el +{EV_MIN_PARLEY*100:.0f}%.")
        if cuota < CUOTA_PARLEY[0]:
            problemas.append(f"Paga {cuota:.2f}: menos de {CUOTA_PARLEY[0]:.2f}.")
    nivel, stake = nivel_stake(prob, ev_)
    if sin_confirmar:  # L38: nada se apuesta con jugadores sin confirmar
        nivel, stake = "PRELIMINAR (falta confirmar jugadores)", 0.0
    return {"prob": prob, "justa": 1 / prob, "minima": minima, "cuota": cuota, "ev": ev_,
            "nivel": nivel, "stake_pct": stake * 100, "sin_confirmar": sin_confirmar,
            "valido": not problemas, "problemas": problemas}


def nivel_stake(prob, ev_, banco=None, inicial=None):
    """(nivel, fraccion del banco). Sin EV (falta la cuota) no hay stake."""
    if ev_ is None:
        return "PENDIENTE DE CUOTA", 0.0
    for nombre, p_min, ev_min, st in NIVELES:
        if prob >= p_min and ev_ >= ev_min:
            if nombre == "FUERTE" and banco and inicial and banco < FRENO * inicial:
                return "FUERTE (freno: banco bajo)", st / 2
            return nombre, st
    return "NO APOSTAR", 0.0


def dos_parleys(candidatos):
    """🅰 el mejor parley con combinada >= 55% y 🅱 el mejor de 33-55%, sin repetir patas."""
    todos = armar_parleys(candidatos, top=500)
    todos.sort(key=lambda x: bool(x[1]["sin_confirmar"]))  # primero los ya confirmados (orden estable)
    a = next((x for x in todos if x[1]["prob"] >= 0.55), None)
    usados = {id(p) for p in a[0]} if a else set()
    b = next((x for x in todos if x[1]["prob"] < 0.55 and not usados & {id(p) for p in x[0]}), None)
    return a, b


def armar_parleys(candidatos, top=5):
    """Prueba todas las combinaciones de 2-3 patas y devuelve las mejores validas.
    Con cuotas de Draftea ordena por EV; sin ellas, por probabilidad."""
    out = []
    for n in range(2, MAX_PATAS + 1):
        for combo in combinations(candidatos, n):
            r = evaluar_parley(list(combo))
            if r["valido"]:
                out.append((list(combo), r))
    out.sort(key=lambda x: -(x[1]["ev"] if x[1]["ev"] is not None else x[1]["prob"]))
    return out[:top]


# ------------------------------------------------------------------ EV
def ev(p, cuota, bank=None, kelly_frac=0.25, cap=0.02):
    """EV por unidad y stake Kelly fraccional con tope 2%."""
    b = cuota - 1
    k = max(0.0, (p * b - (1 - p)) / b) if b > 0 else 0.0
    stake_pct = min(k * kelly_frac, cap)
    res = {
        "prob": p, "cuota": cuota, "implicita": 1 / cuota,
        "edge_pp": (p - 1 / cuota) * 100, "ev_por_unidad": p * b - (1 - p),
        "cuota_justa": 1 / p, "cuota_minima": cuota_minima(p),
        "pasa_cuota_minima": cuota >= cuota_minima(p),
        "kelly_completo_pct": k * 100, f"stake_{int(kelly_frac*100)}%kelly_pct": stake_pct * 100,
    }
    if bank:
        res["stake_mxn"] = round(bank * stake_pct, 2)
    return res


# -------------------------------------------------------------- reporte
def pct(x):
    return f"{x*100:5.1f}%"


def report(lh, la, clave_liga, label, rho=None, cuotas=None, ou25=None, noticia=False,
           local="Local", visita="Visita"):
    lg = liga(clave_liga)
    rho = lg["rho"] if rho is None else rho
    amistoso = clave_liga == "amistoso"
    W = 70
    print("=" * W)
    print(f" {label}   [{lg['nombre']} · valor minimo +{lg['ev_min']*100:.0f}%]")
    if cuotas:
        r, d = hibrido(lh, la, cuotas, ou25, clave_liga, rho, noticia)
        m1, mx, m2 = d["mercado_1x2"]
        print(f" Pinnacle sin margen (power; margen {d['margen_1x2']*100:.1f}%): "
              f"{pct(m1)} / {pct(mx)} / {pct(m2)}  -> xG casa {d['xg_mercado'][0]:.2f} / {d['xg_mercado'][1]:.2f}")
        if d["modelo_1x2"]:
            o1, ox, o2 = d["modelo_1x2"]
            alarma = d["divergencia"] > DIVERGENCIA_MAX
            print(f" Modelo propio (alarma):     {pct(o1)} / {pct(ox)} / {pct(o2)}  · diverge "
                  f"{d['divergencia']*100:.1f} pp" + ("  ⚠ BUSCA LA NOTICIA" if alarma else "  ✓"))
        print(f" Peso del mercado: {d['peso_mercado']*100:.0f}%" + ("  (noticia verificada)" if d["peso_mercado"] < 1 else ""))
        xg_l, xg_v = d["xg_final"]
    else:
        if lh is None:
            raise SystemExit("Sin cuotas hacen falta los dos xG del modelo.")
        r = markets_desde_matrix(matrix(lh, la, rho))
        xg_l, xg_v = lh, la
        print(f" SOLO MODELO ⚪ (xG {lh:.2f} / {la:.2f}): sin momios reales nada es pick firme (L27)")
    if lg["nota"]:
        print(f" Nota liga: {lg['nota']}")
    if es_grande_vs_chico(xg_l, xg_v):
        print(" ⚠ GRANDE vs CHICO: distribucion bimodal. Nada de lineas de goles (L2).")
    print("=" * W)
    print(f"1X2        {pct(r['1'])} / {pct(r['X'])} / {pct(r['2'])}"
          f"   1X {pct(r['1X'])}  X2 {pct(r['X2'])}  12 {pct(r['12'])}")
    print(f"Goles      O1.5 {pct(r['over_1.5'])}  O2.5 {pct(r['over_2.5'])}  U3.5 {pct(r['under_3.5'])}"
          f"  BTTS {pct(r['BTTS_si'])}")
    print("Marcadores: " + " · ".join(f"{i}-{j} {p*100:.1f}%" for (i, j), p in r["_exactos"][:6]))
    print("-" * W)
    print(f"PRECIOS  — mercado · prob · justa · MINIMA en Draftea o Caliente (+{lg['ev_min']*100:.0f}%)   ⭐ = segura")
    for x in lista_filtrada(r, clave_liga, xg_l, xg_v, local, visita, amistoso):
        marca = "🔴" if x["nota"] else ("⭐" if x["segura"] else "  ")
        extra = f"  — {x['nota']}" if x["nota"] else ""
        print(f" {marca} {x['mercado']:<44} {pct(x['prob'])}  {x['justa']:5.2f}  mín {x['minima']:.2f}{extra}")
    if lg["pa"] and cuotas:
        print("PAGO ANTICIPADO (Moneyline prepartido, sin empate). P.A. = +2 goles: Draftea y Caliente."
              " P.A.(1) = +1 gol: solo Draftea, solo si el partido lo dice")
        for nombre, p_gana, a, b in ((local, r["1"], xg_l, xg_v), (visita, r["2"], xg_v, xg_l)):
            for ventaja, etiqueta in ((2, "P.A."), (1, "P.A.(1)")):  # P.A.(1): solo Draftea
                p = min(0.99, p_gana + pa_extra(a, b, ventaja))
                print(f"    Moneyline → {nombre} con {etiqueta:<8}{'':<{max(0, 25 - len(nombre))}} {pct(p)}  "
                      f"{1/p:5.2f}  mín {cuota_minima(p, lg['ev_min'], piso=1.0):.2f}")
    print(f" En Caliente: {EQUIVALENCIAS_CALIENTE}")
    print("=" * W)
    print()
    return r


def _parse_pata(txt):
    """'evento|mercado|prob|cuota|liga|ok' — 'ok' (6o campo) = jugadores confirmados (L38)."""
    ev_, mer, prob, cuota, *resto = [s.strip() for s in txt.split("|")]
    p = float(prob)
    return {"evento": ev_, "mercado": mer, "prob": p / 100 if p > 1 else p,
            "cuota": None if cuota in ("", "-") else float(cuota),
            "liga": resto[0] if resto else "default",
            "confirmado": len(resto) > 1 and resto[1].lower() in ("ok", "si", "sí", "confirmado")}


def _imprimir_parley(patas, res, banco=None):
    for p in patas:
        c = f"{p['cuota']:.2f}" if p.get("cuota") else "  ? "
        print(f"   · {p['evento']}: {p['mercado']}  ({p['prob']*100:.1f}%, cuota {c})")
    txt = (f"   Combinada {pct(res['prob'])} · justa {res['justa']:.2f} · "
           f"mínima {res['minima']:.2f} (Draftea o Caliente)")
    if res["cuota"]:
        txt += f" · paga {res['cuota']:.2f} · EV {res['ev']*100:+.1f}%"
    print(txt)
    pesos = f" = ${banco * res['stake_pct'] / 100:,.0f} de ${banco:,.0f}" if banco and res["stake_pct"] else ""
    print(f"   💵 {res['nivel']}: {res['stake_pct']:.0f}% del banco{pesos}")
    if not res["valido"]:
        print("   ❌ NO")
    elif res["cuota"]:
        print("   ✅ PARLEY CON VALOR")
    else:
        print(f"   🟡 ARMADO: entra solo si Draftea o Caliente pagan {res['minima']:.2f} o más por el combinado")
    for pr in res["problemas"]:
        print("      - " + pr)


def _prueba():
    # power: suma 1 y le da al favorito MAS que el multiplicativo (sesgo favorito-longshot)
    pw, m = devig([1.30, 5.60, 10.5])
    mu, _ = devig([1.30, 5.60, 10.5], "multiplicativo")
    assert abs(sum(pw) - 1) < 1e-9 and pw[0] > mu[0] and pw[2] < mu[2] and m > 0
    # pago anticipado: con ventaja enorme es P(gana) exacto; +2 suma poco; +1 suma mas
    ganar = sum(p for (i, j), p in matrix(1.5, 1.1, 0).items() if i > j)
    assert abs(p_pago_anticipado(1.5, 1.1, 99) - ganar) < 1e-6
    assert 0 < pa_extra(1.5, 1.1, 2) < 0.04 < pa_extra(1.5, 1.1, 1)
    # cuota minima: +3% sobre la justa, piso 1.30
    assert abs(cuota_minima(0.6) - 1.03 / 0.6) < 1e-9 and cuota_minima(0.9) == 1.30
    # parley: la pata sin valor lo invalida; con valor propio, EV = producto
    a = {"evento": "A", "mercado": "a", "prob": 0.72, "cuota": 1.47, "liga": "nfl"}
    b = {"evento": "B", "mercado": "b", "prob": 0.60, "cuota": 1.75, "liga": "mls"}
    c = {"evento": "C", "mercado": "c", "prob": 0.84, "cuota": 1.15, "liga": "nfl"}
    r = evaluar_parley([a, b])
    assert r["valido"] and abs(r["ev"] - (0.72 * 1.47 * 0.60 * 1.75 - 1)) < 1e-9
    assert not evaluar_parley([a, c])["valido"]
    assert [x["evento"] for x in armar_parleys([a, b, c])[0][0]] == ["A", "B"]
    # v6: sin confirmar no hay stake; confirmado y con EV +26% -> NORMAL (prob 43% < 55%)
    assert r["stake_pct"] == 0 and r["nivel"].startswith("PRELIMINAR")
    a2, b2 = dict(a, confirmado=True), dict(b, confirmado=True)
    assert evaluar_parley([a2, b2])["nivel"] == "BUENO" and evaluar_parley([a2, b2])["stake_pct"] == 5
    assert nivel_stake(0.60, 0.12) == ("FUERTE", 0.10)
    m1 = {"evento": "M", "mercado": "Moneyline → X (con P.A.(1))", "prob": 0.8, "cuota": 1.5, "liga": "mls"}
    assert not evaluar_parley([a2, m1])["valido"]  # L40: MLS con P.A.(1) fuera de parleys
    assert nivel_stake(0.60, 0.12, banco=600, inicial=1000)[1] == 0.05
    assert nivel_stake(0.60, 0.03) == ("CHICO", 0.03) and nivel_stake(0.60, -0.03) == ("MINIMO", 0.02)
    assert nivel_stake(0.60, -0.08)[0] == "NO APOSTAR" and nivel_stake(0.60, None)[1] == 0
    # combo: gana local y over 2.5 estan correlacionados (conjunta > producto); 1 y 2 nunca juntos
    mm = matrix(1.6, 1.0, -0.05)
    conj, ind = prob_combo(mm, ["1", "over_2.5"])
    assert conj > ind and prob_combo(mm, ["1", "2"])[0] == 0
    assert abs(prob_combo(mm, ["local_over_0.5"])[0] - (1 - sum(p for (i, _), p in mm.items() if i == 0))) < 1e-12
    # comparar: la mejor casa es la que paga mas; margen = suma de inversas - 1
    filas, mg = comparar({"pinnacle": [2.0, 2.0], "draftea": [1.95, 1.90], "caliente": [1.90, 2.06]})
    assert filas[0]["mejor"] == "draftea" and filas[1]["mejor"] == "caliente"
    assert abs(mg["pinnacle"]) < 1e-12 and mg["draftea"] > 0
    print("autoprueba ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Motor Parleys Método v5")
    ap.add_argument("lambdas", nargs="*", type=float, help="xG local y visita del modelo (opcional con --cuotas)")
    ap.add_argument("--liga", default="default", help=", ".join(LIGAS))
    ap.add_argument("--rho", type=float)
    ap.add_argument("--label", default="Partido")
    ap.add_argument("--local", default="Local")
    ap.add_argument("--visita", default="Visita")
    ap.add_argument("--cuotas", nargs=3, type=float, metavar=("1", "X", "2"),
                    help="cuotas 1X2 de Pinnacle (la probabilidad sale de aqui)")
    ap.add_argument("--ou25", nargs=2, type=float, metavar=("OVER", "UNDER"))
    ap.add_argument("--noticia", action="store_true",
                    help="noticia verificada que el mercado aun no descuenta: el modelo pesa 50%%")
    ap.add_argument("--fuerzas", nargs=4, type=float,
                    metavar=("ATQ_L", "DEF_V", "ATQ_V", "DEF_L"))
    ap.add_argument("--devig", nargs="+", type=float)
    ap.add_argument("--ev", nargs=2, type=float, metavar=("PROB", "CUOTA"))
    ap.add_argument("--bank", type=float)
    ap.add_argument("--banco", type=float, help="banco actual en pesos (para el stake de los parleys)")
    ap.add_argument("--inicial", type=float, default=1000, help="banco inicial (para el freno)")
    ap.add_argument("--dos", nargs="+", metavar="'evento|mercado|prob|cuota|liga|ok'",
                    help="patas candidatas: arma el parley 🅰 seguro y el 🅱 rendimiento del dia")
    ap.add_argument("--parley", nargs="+", metavar="'evento|mercado|prob|cuota_draftea|liga'")
    ap.add_argument("--armar", nargs="+", metavar="'evento|mercado|prob|cuota_draftea|liga'")
    ap.add_argument("--comparar", nargs="+", metavar="casa:c1,c2[,c3]",
                    help="mismo mercado en varias casas; 'pinnacle' da el precio justo")
    ap.add_argument("--etiquetas", help="nombres de los resultados, separados por coma")
    ap.add_argument("--probs", help="probabilidades justas ya calculadas (p.ej. con P.A.), separadas por coma")
    ap.add_argument("--combo", help="mercados del mismo partido unidos con &: 1&over_1.5, X2&BTTS_no ...")
    ap.add_argument("--cuota-combo", type=float, help="cuota del combo en la casa")
    ap.add_argument("--prueba", action="store_true")
    a = ap.parse_args()

    if a.prueba:
        _prueba()
    elif a.devig:
        probs, margin = devig(a.devig)
        print(f"Margen de la casa: {margin*100:.2f}%  (sin margen: metodo power)")
        for o, p in zip(a.devig, probs):
            print(f"  cuota {o:5.2f} -> implicita {100/o:5.1f}%  JUSTA {p*100:5.1f}% ({1/p:.2f})"
                  f"  mín {cuota_minima(p):.2f} (Draftea o Caliente)")
    elif a.ev:
        p = a.ev[0] / 100 if a.ev[0] > 1 else a.ev[0]
        for k, v in ev(p, a.ev[1], a.bank).items():
            print(f"  {k:<26} {v}")
    elif a.parley:
        patas = [_parse_pata(t) for t in a.parley]
        _imprimir_parley(patas, evaluar_parley(patas), a.banco)
    elif a.dos:
        pa_, pb_ = dos_parleys([_parse_pata(t) for t in a.dos])
        total = 0.0
        for etiqueta, x in (("🅰 PARLEY SEGURO", pa_), ("🅱 PARLEY RENDIMIENTO", pb_)):
            print(etiqueta)
            if not x:
                print("   NO HAY con valor entre estas patas.")
                continue
            res = x[1]
            if a.banco and res["nivel"].startswith("FUERTE"):
                res["nivel"], f = nivel_stake(res["prob"], res["ev"], a.banco, a.inicial)
                res["stake_pct"] = f * 100
            total += res["stake_pct"]
            _imprimir_parley(x[0], res, a.banco)
        if total > TOPE_DIA * 100:
            print(f"⚠ Suman {total:.0f}% del banco: el tope diario es {TOPE_DIA*100:.0f}%. Baja el 🅱 a lo que falte.")
    elif a.comparar:
        casas = {}
        for t in a.comparar:
            casa, cs = t.split(":", 1)
            casas[casa.strip()] = [float(x) for x in cs.split(",")]
        probs = [float(x) / (100 if float(x) > 1 else 1) for x in a.probs.split(",")] if a.probs else None
        filas, margenes = comparar(casas, a.etiquetas.split(",") if a.etiquetas else None, probs)
        print("Margen de cada casa: " + " · ".join(f"{c} {m*100:.1f}%" for c, m in margenes.items()))
        for f in filas:
            evs = "  ".join(f"{c} {casas[c][filas.index(f)]:.2f} ({e*100:+.1f}%)" for c, e in f["evs"].items())
            sello = "🟢" if f["mejor"] and f["evs"][f["mejor"]] >= EV_MIN else "  "
            print(f" {sello} {f['resultado']:<14} {pct(f['prob'])} justa {f['justa']:5.2f} | {evs}"
                  + (f"  -> mejor: {f['mejor']}" if f["mejor"] else ""))
    elif a.combo:
        if not a.cuotas:
            ap.error("--combo necesita --cuotas de Pinnacle (y --ou25 si hay)")
        _, d = hibrido(None, None, a.cuotas, a.ou25, a.liga, a.rho)
        m = matrix(*d["xg_final"], liga(a.liga)["rho"] if a.rho is None else a.rho)
        claves = [c.strip() for c in a.combo.split("&")]
        conj, ind = prob_combo(m, claves)
        ev_min = liga(a.liga)["ev_min"]
        print(f"Combo {' + '.join(claves)}: conjunta {pct(conj)} (independientes {pct(ind)}, "
              f"correlacion x{conj/ind:.2f}) · justa {1/conj:.2f} · mínima {(1+ev_min)/conj:.2f}")
        if a.cuota_combo:
            e = conj * a.cuota_combo - 1
            print(f"   La casa paga {a.cuota_combo:.2f} -> EV {e*100:+.1f}% "
                  + ("🟢 con valor" if e >= ev_min else "🟡 valor chico: no llega al minimo" if e >= 0 else "🔴 sin valor"))
    elif a.armar:
        mejores = armar_parleys([_parse_pata(t) for t in a.armar])
        if not mejores:
            print("PARLEY: NO HAY con valor entre estas patas.")
        for i, (patas, res) in enumerate(mejores, 1):
            print(f"#{i}")
            _imprimir_parley(patas, res, a.banco)
    elif a.fuerzas:
        lh, la = xg_desde_fuerzas(*a.fuerzas, a.liga)
        print(f"xG local {lh:.2f} · xG visita {la:.2f}")
        report(lh, la, a.liga, a.label, a.rho, a.cuotas, a.ou25, a.noticia, a.local, a.visita)
    elif len(a.lambdas) == 2 or a.cuotas:
        lh, la = (a.lambdas + [None, None])[:2] if len(a.lambdas) == 2 else (None, None)
        report(lh, la, a.liga, a.label, a.rho, a.cuotas, a.ou25, a.noticia, a.local, a.visita)
    else:
        ap.error("da --cuotas (y opcional 2 xG), o usa --fuerzas / --devig / --ev / --parley / --armar / --comparar / --combo / --prueba")
