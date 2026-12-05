#!/usr/bin/env python3
"""
Calibracion — Parleys Método v4.0

Lee registro/picks.csv y contesta la unica pregunta que importa:
¿cuando digo 75%, acierto 75%?

  python motor/calibracion.py              -> reporte en pantalla
  python motor/calibracion.py --tablero    -> ademas escribe registro/_tablero/*.json
                                              (un archivo por pick, para subir al tablero)
  python motor/calibracion.py --prueba     -> autoprueba de la estadistica

v5 (L35): acertar no es ganar. Lo que manda es el VALOR REAL:
  - ROI con la prueba t de Buchdahl: t = ROI*sqrt(n) / sqrt((1+ROI)(cuota_media-1-ROI)).
    p < 0.05 = probablemente habilidad; si no, todavia puede ser suerte.
  - CLV = cuota_tomada / cuota_cierre - 1, con cuota_cierre = la cuota JUSTA de
    Pinnacle al cierre. CLV medio > 0 sostenido es la mejor senal de ventaja real.

Reglas que aplica (no las decide el humor del dia):
  - Una banda solo se juzga con 20+ picks (L9).
  - Si una banda con 20+ picks acierta 5 pp o mas POR DEBAJO de lo prometido,
    el sistema esta inflado: sugiere el factor para encoger las probabilidades.
  - Si acierta muy por encima, NO se suben las probabilidades hasta 50+ picks:
    una racha buena es la forma mas comun de engañarse.
"""
import argparse
import csv
import json
import math
import os
import sys
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

RAIZ = os.path.join(os.path.dirname(__file__), "..")
CSV = os.path.join(RAIZ, "registro", "picks.csv")
SALIDA_TABLERO = os.path.join(RAIZ, "registro", "_tablero")

BANDAS = [(0.70, 0.75, "70–75%"), (0.75, 0.80, "75–80%"), (0.80, 1.01, "80%+")]
MUESTRA_MINIMA = 20


def leer(ruta=CSV):
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for r in filas:
        r["prob"] = float(r["prob"])
        r["cuota_min"] = float(r["cuota_min"]) if r["cuota_min"] else None
        r["cuota_tomada"] = float(r["cuota_tomada"]) if r["cuota_tomada"] else None
        r["cuota_cierre"] = float(r["cuota_cierre"]) if r.get("cuota_cierre") else None
        r["es_parley"] = r["es_parley"] == "1"
    return filas


def resumen(filas):
    cerrados = [r for r in filas if r["estado"] in ("gano", "perdio")]
    if not cerrados:
        return {"n": 0}
    n = len(cerrados)
    g = sum(r["estado"] == "gano" for r in cerrados)
    prob_media = sum(r["prob"] for r in cerrados) / n
    brier = sum((r["prob"] - (r["estado"] == "gano")) ** 2 for r in cerrados) / n
    con_cuota = [r for r in cerrados if r["cuota_tomada"]]
    roi = None
    if con_cuota:
        pnl = sum((r["cuota_tomada"] - 1) if r["estado"] == "gano" else -1 for r in con_cuota)
        roi = pnl / len(con_cuota)
    return {"n": n, "ganados": g, "acierto": g / n, "prob_media": prob_media,
            "brier": brier, "sesgo_pp": (prob_media - g / n) * 100, "roi": roi,
            "n_con_cuota": len(con_cuota)}


def por_partido(sencillos):
    """L32: las apuestas del mismo partido fallan juntas. Un partido cuenta UNA vez:
    ganado (todas ganaron), perdido (todas perdieron) o mixto."""
    grupos = defaultdict(list)
    for r in sencillos:
        if r["estado"] in ("gano", "perdio"):
            grupos[(r["fecha"], r["evento"])].append(r["estado"])
    out = {"ganado": 0, "perdido": 0, "mixto": 0}
    for estados in grupos.values():
        out["ganado" if set(estados) == {"gano"} else "perdido" if set(estados) == {"perdio"} else "mixto"] += 1
    return out


def por_grupo(filas, clave):
    grupos = defaultdict(list)
    for r in filas:
        grupos[clave(r)].append(r)
    return {k: resumen(v) for k, v in grupos.items()}


def veredicto_banda(lo, hi, s):
    if not s.get("n"):
        return "sin datos"
    if s["n"] < MUESTRA_MINIMA:
        return f"muestra chica ({s['n']}/{MUESTRA_MINIMA}): no se toca nada"
    if s["acierto"] < lo - 0.05:
        factor = s["acierto"] / s["prob_media"]
        return f"INFLADO: multiplicar probabilidades de esta banda por {factor:.2f}"
    return "calibrado"


def pct(x):
    return f"{x*100:.1f}%"


BANCO_INICIAL, META = 1000.0, 2000.0  # plan de bank v6 (L38)


def banco(filas, casa=None):
    """Banco: inicial + ganancia de lo apostado (stake_mxn y cuota_tomada). Con `casa`
    solo cuenta ese banco (L39: 'sim-valor' y 'sim-diario' son bancos de rol aparte)."""
    b, n = BANCO_INICIAL, 0
    for r in filas:
        if casa is not None and r.get("casa") != casa:
            continue
        st = float(r["stake_mxn"]) if r.get("stake_mxn") else 0
        if st and r["cuota_tomada"] and r["estado"] in ("gano", "perdio"):
            b += st * (r["cuota_tomada"] - 1) if r["estado"] == "gano" else -st
            n += 1
    return b, n


def valor_real(filas):
    """ROI y su prueba t (Buchdahl), y CLV. Solo cuentan picks con cuota tomada."""
    c = [r for r in filas if r["estado"] in ("gano", "perdio") and r["cuota_tomada"]]
    out = {"n": len(c)}
    if c:
        n = len(c)
        roi = sum((r["cuota_tomada"] - 1) if r["estado"] == "gano" else -1 for r in c) / n
        o = sum(r["cuota_tomada"] for r in c) / n
        den = (1 + roi) * (o - 1 - roi)
        t = roi * math.sqrt(n) / math.sqrt(den) if den > 0 else 0.0
        out.update(roi=roi, cuota_media=o, t=t, p=0.5 * math.erfc(t / math.sqrt(2)))
    clv = [r["cuota_tomada"] / r["cuota_cierre"] - 1 for r in filas
           if r["cuota_tomada"] and r.get("cuota_cierre")]
    out["n_clv"] = len(clv)
    out["clv"] = sum(clv) / len(clv) if clv else None
    # CLV justo (L37): cuanto se movio el mercado hacia el pick entre el analisis y
    # el cierre. No necesita la cuota tomada: mide si elegimos antes que el mercado.
    mov = [(1 / r["cuota_cierre"]) / r["prob"] - 1 for r in filas
           if r.get("cuota_cierre") and not r["es_parley"]]
    out["n_mov"] = len(mov)
    out["mov"] = sum(mov) / len(mov) if mov else None
    out["mov_favor"] = sum(1 for x in mov if x > 0.001)
    return out


def reporte(filas):
    sencillos = [r for r in filas if not r["es_parley"]]
    parleys = [r for r in filas if r["es_parley"]]
    s = resumen(sencillos)
    print("=" * 64)
    print(" CALIBRACIÓN — Parleys Método")
    print("=" * 64)
    if not s["n"]:
        print("Sin picks calificados todavía.")
        return
    print(f"Sencillos: {s['ganados']}/{s['n']} = {pct(s['acierto'])}  ·  prob. media prometida {pct(s['prob_media'])}")
    print(f"Brier: {s['brier']:.3f}  (bajo 0.20 = bien calibrado)  ·  sesgo {s['sesgo_pp']:+.1f} pp "
          f"({'optimista' if s['sesgo_pp'] > 0 else 'conservador'})")
    if s["roi"] is not None:
        print(f"ROI (solo picks con cuota tomada, {s['n_con_cuota']}): {s['roi']*100:+.1f}%")
    else:
        print("ROI: sin cuotas tomadas registradas. Anota la cuota real en 'cuota_tomada'.")
    p = resumen(parleys)
    if p["n"]:
        print(f"Parleys: {p['ganados']}/{p['n']}")
    for etiqueta, casa in (("BANCO DE PRUEBA", "sim-diario"),):  # L42: un solo banco imaginario
        b, nb = banco(filas, casa)
        print(f"{etiqueta}: ${b:,.0f} (inicio ${BANCO_INICIAL:,.0f}, meta ${META:,.0f}) · {nb} apuestas calificadas")
    reales = [r for r in filas if not (r.get("casa") or "").startswith("sim")]
    b, nb = banco(reales)
    print(f"BANCO REAL: ${b:,.0f} · {nb} apuestas reales con stake")
    print("-" * 64)
    v = valor_real(filas)
    print("VALOR REAL (lo que manda desde v5, L35)")
    if v["n"]:
        print(f"  ROI {v['roi']*100:+.1f}% en {v['n']} apuestas con cuota tomada (media {v['cuota_media']:.2f})"
              f" · t {v['t']:.2f} · p {v['p']:.3f} -> "
              + ("probablemente habilidad" if v["p"] < 0.05 else "todavia puede ser suerte"))
    else:
        print("  Sin cuotas tomadas: no se puede saber si se gana dinero. Anota 'cuota_tomada' SIEMPRE.")
    for casa in sorted({r.get("casa") for r in filas if r.get("casa")}):
        vc = valor_real([r for r in filas if r.get("casa") == casa])
        if vc["n"]:
            print(f"  {casa}: ROI {vc['roi']*100:+.1f}% en {vc['n']} apuestas (p {vc['p']:.3f})")
    if v["clv"] is not None:
        print(f"  CLV medio {v['clv']*100:+.1f}% en {v['n_clv']} picks "
              + ("(le ganas al cierre: señal de ventaja)" if v["clv"] > 0 else "(no le ganas al cierre)"))
    else:
        print("  CLV: falta la cuota tomada o 'cuota_cierre' (python motor/momios.py --cierre).")
    if v["mov"] is not None:
        print(f"  CLV justo (el mercado se movio hacia el pick): {v['mov']*100:+.1f}% medio en {v['n_mov']} picks, "
              f"{v['mov_favor']} a favor")
    print("-" * 64)
    print("POR BANDA (¿el 75% acierta 75%?)")
    for lo, hi, nombre in BANDAS:
        b = resumen([r for r in sencillos if lo <= r["prob"] < hi])
        if b["n"]:
            print(f"  {nombre:<7} {b['ganados']:>2}/{b['n']:<2} = {pct(b['acierto']):>6}  "
                  f"prometido {pct(b['prob_media'])}  -> {veredicto_banda(lo, hi, b)}")
    print("-" * 64)
    print("POR TIPO DE MERCADO")
    for k, v in sorted(por_grupo(sencillos, lambda r: r["tipo"]).items()):
        print(f"  {k:<10} {v['ganados']:>2}/{v['n']:<2} = {pct(v['acierto'])}")
    print("POR DEPORTE")
    for k, v in sorted(por_grupo(sencillos, lambda r: r["deporte"]).items()):
        print(f"  {k:<10} {v['ganados']:>2}/{v['n']:<2} = {pct(v['acierto'])}")
    pp = por_partido(sencillos)
    print(f"POR PARTIDO (L32: cada partido cuenta una vez) — {pp['ganado']} ganados · "
          f"{pp['perdido']} perdidos · {pp['mixto']} mixtos")
    print("-" * 64)
    fallos = [r for r in sencillos + parleys if r["estado"] == "perdio"]
    print("FALLOS Y SU CAJA")
    for r in fallos:
        print(f"  ❌ {r['fecha']} {r['evento']} — {r['mercado']} ({pct(r['prob'])}) "
              f"[{r['clasificacion'] or 'sin clasificar'}]")
    pend = [r for r in filas if r["estado"] == "pendiente"]
    print(f"PENDIENTES: {len(pend)}")
    for r in pend:
        print(f"  ⏳ {r['fecha']} {r['evento']} — {r['mercado']} ({pct(r['prob'])})")
    print("=" * 64)


def exportar_tablero(filas):
    """Un JSON por pick en registro/_tablero/picks/<id>.json, listo para
    ArtifactData batch (file_path). El tablero calcula todo lo demas."""
    carpeta = os.path.join(SALIDA_TABLERO, "picks")
    os.makedirs(carpeta, exist_ok=True)
    for r in filas:
        doc = {k: r.get(k, "") for k in ("id", "fecha", "deporte", "competicion", "liga", "evento",
                                 "mercado", "tipo", "prob", "cuota_min", "cuota_tomada", "cuota_cierre", "casa", "stake_mxn",
                                 "estado", "marcador", "clasificacion", "modelo", "es_parley",
                                 "nota")}
        with open(os.path.join(carpeta, f"{r['id']}.json"), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"Tablero: {len(filas)} archivos en {os.path.relpath(carpeta, RAIZ)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=CSV)
    ap.add_argument("--tablero", action="store_true")
    ap.add_argument("--prueba", action="store_true")
    a = ap.parse_args()
    if a.prueba:
        # Ejemplo publicado por Buchdahl: 200 apuestas, ROI +10%, cuota media 1.66 -> p ~ 0.036
        f = ([{"estado": "gano", "cuota_tomada": 1.66}] * 132 + [{"estado": "perdio", "cuota_tomada": 1.66}] * 68)
        v = valor_real(f)
        assert abs(v["roi"] - (132 * 0.66 - 68) / 200) < 1e-9
        # por partido: dos fallos del mismo partido son UN partido perdido
        sp = [{"fecha": "d", "evento": "A", "estado": "perdio"}, {"fecha": "d", "evento": "A", "estado": "perdio"},
              {"fecha": "d", "evento": "B", "estado": "gano"}, {"fecha": "d", "evento": "B", "estado": "perdio"}]
        assert por_partido(sp) == {"ganado": 0, "perdido": 1, "mixto": 1}
        bb = [{"stake_mxn": "100", "cuota_tomada": 2.0, "estado": "gano"},
              {"stake_mxn": "30", "cuota_tomada": 2.8, "estado": "perdio"},
              {"stake_mxn": "", "cuota_tomada": None, "estado": "gano"}]
        assert banco(bb) == (BANCO_INICIAL + 100 - 30, 2)
        t = 0.1 * math.sqrt(200) / math.sqrt(1.1 * 0.56)
        assert abs(0.5 * math.erfc(t / math.sqrt(2)) - 0.036) < 0.001
        print("autoprueba ok")
        sys.exit()
    datos = leer(a.csv)
    reporte(datos)
    if a.tablero:
        exportar_tablero(datos)
