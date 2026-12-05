"""
Momios reales para el analisis (L27: la probabilidad solo sale de cuotas reales).

Fuente: The Odds API (plan gratis, 500 creditos/mes). Pinnacle es la linea mas
afilada del mundo: su precio sin margen es la probabilidad del sistema (L35).
Betsson queda solo como referencia de casa blanda; el apostador apuesta en Draftea y Caliente (L36).

  setx ODDS_API_KEY "tu_key"                      (una vez, en Windows)
  python motor/momios.py                           lineas crudas de las ligas de siempre
  python motor/momios.py --justos                  TABLA DE PRECIOS: prob, cuota justa y
                                                   minima en Draftea o Caliente de cada mercado
  python motor/momios.py soccer_mexico_ligamx --justos --guardar
  python motor/momios.py --prueba                  autoprueba sin internet

Creditos: 1 por deporte y por mercado (h2h + totals = 2; NFL suma spreads).
Antes se consulta /events, que no gasta, para saltar las ligas sin partidos.
--guardar deja una foto en registro/momios/ (sirve para CLV y para ver si una
linea se movio raro: filtro de amanos, L22).
--movimiento compara la primera y la ultima foto guardada de cada partido (no
gasta creditos): +2 pp = "steam", el precio se movio y la casa blanda puede
seguir con la cuota vieja (valor, L36); +5 pp sin noticia = alarma de amano (L22).
--cierre (L37, no gasta creditos): a cada pick sin cuota_cierre le pone la cuota
JUSTA de la ultima foto antes del partido. Con eso se mide el CLV: si el mercado
se movio hacia nuestros picks, hay habilidad aunque la racha diga otra cosa.
"""
import csv
import glob
import json
import os
import sys
import unicodedata
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(__file__))
from poisson import cuota_minima, devig, hibrido, liga, mercados_draftea, pa_extra, report  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# deporte de la API -> liga del motor (la liga decide EV minimo y Pago Anticipado)
LIGA_MOTOR = {
    "soccer_mexico_ligamx": "ligamx", "soccer_usa_mls": "mls",
    "soccer_epl": "europa", "soccer_spain_la_liga": "europa", "soccer_italy_serie_a": "europa",
    "soccer_germany_bundesliga": "europa", "soccer_france_ligue_one": "europa",
    "soccer_netherlands_eredivisie": "europa", "soccer_uefa_champs_league": "europa",
    "soccer_uefa_europa_league": "europa", "soccer_brazil_campeonato": "brasil",
    "soccer_argentina_primera_division": "argentina",
}
DEPORTES = list(LIGA_MOTOR) + ["americanfootball_nfl", "baseball_mlb", "mma_mixed_martial_arts"]
CASAS = "pinnacle,betsson"
MX = timezone(timedelta(hours=-6))  # hora del centro de Mexico (sin horario de verano)
RAIZ = os.path.join(os.path.dirname(__file__), "..")
API = "https://api.the-odds-api.com/v4/sports"


def _get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r), r.headers.get("x-requests-remaining")


def hay_partidos(deporte, key, horas=48):
    """/events no gasta creditos: evita pagar por ligas vacias (p.ej. fecha FIFA)."""
    try:
        eventos, _ = _get(f"{API}/{deporte}/events/?apiKey={key}")
    except Exception:
        return True  # si falla, mejor gastar el credito que perder el partido
    ahora = datetime.now(timezone.utc)
    return any(ahora < datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00"))
               < ahora + timedelta(hours=horas) for e in eventos)


def bajar(deporte, key):
    mercados = "h2h,totals,spreads" if deporte == "americanfootball_nfl" else "h2h,totals"
    return _get(f"{API}/{deporte}/odds/?apiKey={key}&bookmakers={CASAS}"
                f"&markets={mercados}&oddsFormat=decimal")


def _proximos(eventos, horas):
    ahora = datetime.now(timezone.utc)
    for e in sorted(eventos, key=lambda e: e["commence_time"]):
        t = datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00"))
        if ahora < t <= ahora + timedelta(hours=horas):
            yield e, t


def lineas(eventos, horas=48):
    """Texto por partido: hora de Mexico, casa, 1X2 y totales. Solo las proximas `horas`."""
    out = []
    for e, t in _proximos(eventos, horas):
        out.append(f"{e['home_team']} vs {e['away_team']} ({t.astimezone(MX):%a %d %H:%M} MX)")
        for b in e.get("bookmakers", []):
            partes = []
            for m in b["markets"]:
                if m["key"] == "h2h":
                    partes.append(" / ".join(f"{o['name']} {o['price']:.2f}" for o in m["outcomes"]))
                elif m["key"] in ("totals", "spreads"):
                    partes.append(" / ".join(f"{o['name']} {o.get('point')} {o['price']:.2f}"
                                             for o in m["outcomes"]))
            out.append(f"   {b['title']:<9} " + " | ".join(partes))
    return out


def _mercados(e, casa):
    for b in e.get("bookmakers", []):
        if b["key"] == casa:
            return {m["key"]: m["outcomes"] for m in b["markets"]}
    return {}


def candidatos(eventos, deporte, horas=48, ev_min=0.02, p_min=0.55):
    """L39 (simulacion en rol): patas con valor contra la cuota REAL de una casa blanda
    (Betsson, margen parecido a Draftea/Caliente). Probabilidad = Pinnacle sin margen;
    en futbol el Moneyline suma el Pago Anticipado de 2 goles (lo dan Draftea y Caliente).
    No se supone P.A.(1). Devuelve lineas listas para `poisson.py --dos`."""
    clave = LIGA_MOTOR.get(deporte)
    out = []
    for e, t in _proximos(eventos, horas):
        H, A = e["home_team"], e["away_team"]
        pin, bet = _mercados(e, "pinnacle"), _mercados(e, "betsson")
        if "h2h" not in pin or "h2h" not in bet:
            continue
        ev_txt = f"{H} vs {A} ({t.astimezone(MX):%a %d %H:%M})"
        pares = []  # (mercado, prob, cuota_betsson)
        bh2h = {o["name"]: o["price"] for o in bet["h2h"]}
        h2h = {o["name"]: o["price"] for o in pin["h2h"]}
        if clave and "Draw" in h2h:
            ou = None
            for casa in (pin, bet):
                tot = {o["name"]: o["price"] for o in casa.get("totals", []) if o.get("point") == 2.5}
                if len(tot) == 2:
                    ou = [tot["Over"], tot["Under"]]
                    break
            r, d = hibrido(None, None, [h2h[H], h2h["Draw"], h2h[A]], ou, clave)
            lh, la = d["xg_final"]
            pa = liga(clave)["pa"]
            for nombre, c, extra in ((H, "1", pa_extra(lh, la, 2)), (A, "2", pa_extra(la, lh, 2))):
                if nombre in bh2h:
                    pares.append((f"Moneyline → {nombre}" + (" (con P.A.)" if pa else ""),
                                  min(0.99, r[c] + (extra if pa else 0)), bh2h[nombre]))
            btot = {o["name"]: o["price"] for o in bet.get("totals", []) if o.get("point") == 2.5}
            for lado, c in (("Over", "over_2.5"), ("Under", "under_2.5")):
                if lado in btot:
                    pares.append((f"Total de Goles → {lado} 2.5", r[c], btot[lado]))
        else:
            for key, nombre in (("h2h", "Moneyline"), ("spreads", "Spread"), ("totals", "Total")):
                outs = pin.get(key)
                if not outs:
                    continue
                probs, _ = devig([o["price"] for o in outs])
                for o, p in zip(outs, probs):
                    b = next((x["price"] for x in bet.get(key, [])
                              if x["name"] == o["name"] and x.get("point") == o.get("point")), None)
                    if b:
                        punto = f" {o['point']:+g}" if key == "spreads" else (f" {o['point']:g}" if key == "totals" else "")
                        pares.append((f"{nombre} → {o['name']}{punto}", p, b))
        for mercado, p, cuota in pares:
            if p >= p_min and p * cuota - 1 >= ev_min:
                out.append(f"{ev_txt}|{mercado}|{p:.3f}|{cuota:.2f}|{clave or deporte.split('_')[0]}")
    return out


def justos(eventos, deporte, horas=48):
    """Tabla de precios con Pinnacle sin margen. Futbol: el reporte completo del
    motor (goles, doble oportunidad, Pago Anticipado). Otros: moneyline, spread y total."""
    clave = LIGA_MOTOR.get(deporte)
    for e, t in _proximos(eventos, horas):
        H, A = e["home_team"], e["away_team"]
        pin, bet = _mercados(e, "pinnacle"), _mercados(e, "betsson")
        cuando = f"{t.astimezone(MX):%a %d %H:%M} MX"
        if "h2h" not in pin:
            print(f"{H} vs {A} ({cuando}): Pinnacle sin linea todavia. ⚪ pendiente.\n")
            continue
        h2h = {o["name"]: o["price"] for o in pin["h2h"]}
        if clave and "Draw" in h2h:
            ou = None
            for casa in (pin, bet):  # el motor necesita la linea 2.5 exacta
                tot = {o["name"]: o["price"] for o in casa.get("totals", []) if o.get("point") == 2.5}
                if len(tot) == 2:
                    ou = [tot["Over"], tot["Under"]]
                    break
            report(None, None, clave, f"{H} vs {A} ({cuando})", cuotas=[h2h[H], h2h["Draw"], h2h[A]],
                   ou25=ou, local=H, visita=A)
            continue
        ev_min = liga(clave)["ev_min"] if clave else 0.03
        print("=" * 70)
        print(f" {H} vs {A} ({cuando}) — Pinnacle sin margen · minima en Draftea o Caliente +{ev_min*100:.0f}%")
        for key, nombre in (("h2h", "Moneyline"), ("spreads", "Spread"), ("totals", "Total")):
            outs = pin.get(key)
            if not outs:
                continue
            probs, margen = devig([o["price"] for o in outs])
            for o, p in zip(outs, probs):
                punto = f" {o['point']:+g}" if key == "spreads" else (f" {o['point']:g}" if key == "totals" else "")
                print(f"   {nombre} → {o['name']}{punto:<8} {p*100:5.1f}%  justa {1/p:5.2f}  "
                      f"mín {cuota_minima(p, ev_min, piso=1.0):.2f}")
        print()


STEAM, ALARMA = 0.02, 0.05  # pp de probabilidad justa (L36; L22)
VENTANA_CIERRE = timedelta(minutes=90)  # una foto es "de cierre" si es de los 90 min previos (L37)


def delta_justo(h2h_a, h2h_b):
    """[(resultado, prob_justa_antes, prob_justa_despues)] entre dos fotos del moneyline/1X2."""
    nombres = [o["name"] for o in h2h_a]
    p0, _ = devig([o["price"] for o in h2h_a])
    despues = {o["name"]: o["price"] for o in h2h_b}
    p1, _ = devig([despues[n] for n in nombres])
    return list(zip(nombres, p0, p1))


def movimiento(deporte):
    """Primera vs ultima foto de cada partido: cuanto se movio la probabilidad
    justa de Pinnacle (1X2 / moneyline) y la linea de goles/puntos."""
    fotos = sorted(glob.glob(os.path.join(RAIZ, "registro", "momios", "*", f"{deporte}-*.json")))
    vistos = {}
    for f in fotos:
        cuando = os.path.basename(os.path.dirname(f))[5:] + " " + os.path.basename(f)[-9:-5]
        for e in json.load(open(f, encoding="utf-8")):
            pin = _mercados(e, "pinnacle")
            if "h2h" in pin:
                vistos.setdefault(e["id"], {"e": e, "fotos": []})["fotos"].append((cuando, pin))
    ahora = datetime.now(timezone.utc)
    liga_sensible = LIGA_MOTOR.get(deporte) == "ligamx"
    for v in vistos.values():
        e, fs = v["e"], v["fotos"]
        if len(fs) < 2 or datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00")) < ahora:
            continue
        (t0, a), (t1, b) = fs[0], fs[-1]
        print(f"{e['home_team']} vs {e['away_team']}  ({t0} -> {t1})")
        for n, x, y in delta_justo(a["h2h"], b["h2h"]):
            d = y - x
            marca = ("⚠ ALARMA: sin noticia publica, partido FUERA (L22)" if liga_sensible and abs(d) >= ALARMA
                     else "📈 STEAM: revisa si Draftea/Caliente siguen con la cuota vieja" if d >= STEAM
                     else "📉 se enfria" if d <= -STEAM else "")
            print(f"   {n:<28} {x*100:5.1f}% -> {y*100:5.1f}%  ({d*100:+.1f} pp)  {marca}")
        t_a = {o["name"]: o.get("point") for o in a.get("totals", [])}
        t_b = {o["name"]: o.get("point") for o in b.get("totals", [])}
        if t_a.get("Over") is not None and t_b.get("Over") is not None and t_a["Over"] != t_b["Over"]:
            print(f"   Total: la linea paso de {t_a['Over']} a {t_b['Over']}"
                  + ("  ⚠ ALARMA (L22)" if liga_sensible and abs(t_b['Over'] - t_a['Over']) >= 0.5 else ""))
    if not any(len(v["fotos"]) >= 2 for v in vistos.values()):
        print(f"== {deporte}: hace falta guardar al menos 2 fotos (--justos --guardar) para ver movimiento")


def _palabras(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return {w for w in "".join(c if c.isalnum() else " " for c in t).split() if len(w) >= 4}


def mismo_partido(evento_pick, local, visita):
    """'León vs Juárez' contra 'León' / 'FC Juárez': cada lado comparte una palabra."""
    if " vs " not in evento_pick:
        return False
    a, b = evento_pick.split(" vs ", 1)
    return bool(_palabras(a) & _palabras(local)) and bool(_palabras(b) & _palabras(visita))


def prob_pick(mercado, clave_liga, e):
    """Probabilidad justa de Pinnacle para el mercado de un pick en una foto. None si no se puede."""
    pin = _mercados(e, "pinnacle")
    if "h2h" not in pin or " || " in mercado:
        return None
    H, A = e["home_team"], e["away_team"]
    h2h = {o["name"]: o["price"] for o in pin["h2h"]}
    if "Draw" not in h2h:  # dos resultados (NFL, MLB, MMA): solo moneyline
        if not mercado.startswith("Moneyline → "):
            return None
        probs, _ = devig(list(h2h.values()))
        return dict(zip(h2h, probs)).get(mercado.split("→ ", 1)[1].strip())
    ou = None
    for casa in (pin, _mercados(e, "betsson")):
        tot = {o["name"]: o["price"] for o in casa.get("totals", []) if o.get("point") == 2.5}
        if len(tot) == 2:
            ou = [tot["Over"], tot["Under"]]
            break
    r, d = hibrido(None, None, [h2h[H], h2h["Draw"], h2h[A]], ou, clave_liga or "default")
    base, k = mercado, None
    for sufijo, ventaja in ((" (con P.A.(1))", 1), (" (con P.A.)", 2)):
        if mercado.endswith(sufijo):
            base, k = mercado[: -len(sufijo)], ventaja
    clave = {n: c for n, c, _ in mercados_draftea(r, H, A)}.get(base)
    if clave is None:
        return None
    p = r[clave]
    if k and clave in ("1", "2"):
        lh, la = d["xg_final"]
        p += pa_extra(lh, la, k) if clave == "1" else pa_extra(la, lh, k)
    return min(p, 0.99)


def cierre(ruta_csv=os.path.join(RAIZ, "registro", "picks.csv")):
    """Llena cuota_cierre (cuota justa de la ultima foto ANTES del partido)."""
    fotos = []
    for f in glob.glob(os.path.join(RAIZ, "registro", "momios", "*", "*.json")):
        dia, hhmm = os.path.basename(os.path.dirname(f)), os.path.basename(f)[-9:-5]
        cuando = datetime.strptime(f"{dia} {hhmm}", "%Y-%m-%d %H%M").replace(tzinfo=MX)
        fotos.append((cuando, f))
    fotos.sort()
    with open(ruta_csv, encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    campos = list(filas[0].keys())
    cache = {}
    for _, f in fotos:
        with open(f, encoding="utf-8") as fh:
            cache[f] = json.load(fh)
    hechos = 0
    for r in filas:
        if r.get("cuota_cierre") or r["es_parley"] == "1" or r["estado"] == "descartado":
            continue
        mejor = None
        for cuando, f in fotos:
            for e in cache[f]:
                inicio = datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00"))
                if (inicio - VENTANA_CIERRE <= cuando < inicio
                        and inicio.astimezone(MX).strftime("%Y-%m-%d") == r["fecha"]
                        and mismo_partido(r["evento"], e["home_team"], e["away_team"])):
                    mejor = (cuando, e)  # las fotos van en orden: se queda la ultima
        if not mejor:
            continue
        p = prob_pick(r["mercado"], r["liga"], mejor[1])
        if p:
            r["cuota_cierre"] = f"{1 / p:.3f}"
            hechos += 1
            print(f"  {r['id']} {r['evento']} · {r['mercado']}: {float(r['prob'])*100:.1f}% -> "
                  f"{p*100:.1f}% ({(p - float(r['prob']))*100:+.1f} pp) · foto {mejor[0]:%d/%m %H:%M}")
    with open(ruta_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    print(f"Cierre: {hechos} pick(s) con cuota de cierre nueva.")


def guardar(deporte, eventos):
    ahora = datetime.now(MX)
    carpeta = os.path.join(RAIZ, "registro", "momios", f"{ahora:%Y-%m-%d}")
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, f"{deporte}-{ahora:%H%M}.json"), "w", encoding="utf-8") as f:
        json.dump(eventos, f, ensure_ascii=False)


def _prueba():
    t = (datetime.now(timezone.utc) + timedelta(hours=3)).isoformat().replace("+00:00", "Z")
    ev = [{"home_team": "León", "away_team": "Juárez", "commence_time": t, "bookmakers": [
        {"key": "pinnacle", "title": "Pinnacle", "markets": [
            {"key": "h2h", "outcomes": [{"name": "León", "price": 1.8}, {"name": "Draw", "price": 3.9},
                                        {"name": "Juárez", "price": 4.2}]},
            {"key": "totals", "outcomes": [{"name": "Over", "point": 2.5, "price": 1.72},
                                           {"name": "Under", "point": 2.5, "price": 2.1}]}]}]}]
    txt = lineas(ev)
    assert txt[0].startswith("León vs Juárez"), txt
    assert "León 1.80 / Draw 3.90 / Juárez 4.20" in txt[1] and "Over 2.5 1.72" in txt[1], txt
    assert lineas([{**ev[0], "commence_time": "2000-01-01T00:00:00Z"}]) == []
    assert _mercados(ev[0], "pinnacle")["h2h"][0]["price"] == 1.8
    antes = [{"name": "A", "price": 2.0}, {"name": "B", "price": 2.0}]
    despues = [{"name": "B", "price": 2.2}, {"name": "A", "price": 1.8}]
    (na, a0, a1), (nb, b0, b1) = delta_justo(antes, despues)
    assert na == "A" and abs(a0 - 0.5) < 1e-9 and a1 > 0.5 > b1  # A se volvio favorito
    assert mismo_partido("León vs Juárez", "León", "FC Juárez")
    assert not mismo_partido("León vs Juárez", "Pumas", "FC Juárez")
    p_gana = prob_pick("Moneyline → León", "ligamx", ev[0])
    p_pa1 = prob_pick("Moneyline → León (con P.A.(1))", "ligamx", ev[0])
    assert 0.5 < p_gana < p_pa1 < 0.99 and prob_pick("Total de Goles → Over 2.5", "ligamx", ev[0])
    print("autoprueba ok")


if __name__ == "__main__":
    if "--prueba" in sys.argv:
        _prueba()
        sys.exit()
    if "--cierre" in sys.argv:  # solo archivos locales: no gasta creditos
        cierre()
        sys.exit()
    if "--movimiento" in sys.argv:  # solo archivos locales: no gasta creditos
        for d in [a for a in sys.argv[1:] if not a.startswith("--")] or DEPORTES:
            movimiento(d)
        sys.exit()
    key = os.environ.get("ODDS_API_KEY")
    if not key and os.name == "nt":  # guardada con setx pero la app no se ha reiniciado
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                key = winreg.QueryValueEx(k, "ODDS_API_KEY")[0]
        except OSError:
            pass
    if not key:
        sys.exit("Falta ODDS_API_KEY (ver instrucciones arriba).")
    horas = 48
    if "--horas" in sys.argv:
        horas = int(sys.argv[sys.argv.index("--horas") + 1])
    elegidos = [a for a in sys.argv[1:] if a.startswith(("soccer_", "americanfootball_", "baseball_",
                                                          "basketball_", "mma_", "tennis_", "icehockey_"))]
    for d in elegidos or DEPORTES:
        if not hay_partidos(d, key, horas):
            print(f"== {d}: sin partidos en {horas} h (no se gasto credito)")
            continue
        try:
            eventos, restantes = bajar(d, key)
        except Exception as e:  # un deporte caido no tumba los demas
            print(f"== {d}: ERROR {e}")
            continue
        print(f"== {d}  (creditos restantes: {restantes})")
        if "--guardar" in sys.argv:
            guardar(d, eventos)
        if "--candidatos" in sys.argv:
            print("\n".join(candidatos(eventos, d, horas)) or "   sin patas con valor")
        elif "--justos" in sys.argv:
            justos(eventos, d, horas)
        else:
            print("\n".join(lineas(eventos, horas)) or "   sin partidos")
