# Parleys Método

**Parleys con valor, no con fe.** Un método abierto para armar parleys de fútbol, NFL, MLB y MMA
que calcula la probabilidad real de cada pata con la línea más afilada del mundo (Pinnacle) y solo
apuesta cuando la casa paga **más** de lo que la apuesta vale.

🌐 **Página con resultados:** https://alaskagood.github.io/parleys-metodo/

![Portada de la página](docs/img/captura-compu.png)

> **Solo mayores de 18. No es asesoría financiera.** Las casas tienen margen a su favor y ningún
> método gana siempre. Apuesta solo dinero que puedas perder.

---

## La idea en 30 segundos

Acertar no es ganar. Una apuesta de 80% que pagan a 1.20 **pierde** dinero a la larga
(0.80 × 1.20 = 0.96). Este método no busca "las más seguras": busca las que tienen **valor**.

1. **Probabilidad de Pinnacle sin margen** (método *power*): la probabilidad justa de cada mercado.
2. **Valor contra tu casa:** `EV = probabilidad × cuota − 1`. Solo entran patas con EV positivo.
3. **Jugadores confirmados** (alineaciones, QB, abridores) y alarma de amaño si la línea se mueve raro.
4. **Stake según el valor:** 10% / 5% / 3% / 2% del banco. Los días flojos cuestan poco.

## El arma secreta: el Pago Anticipado

Algunas casas mexicanas pagan tu Moneyline si tu equipo se pone **arriba** en el partido, aunque luego
no gane. El motor calcula cuánto sube tu probabilidad real de cobrar:

![Pago Anticipado](docs/img/pago_anticipado.png)

- **P.A. (+2 goles):** suma 1–2 puntos de probabilidad.
- **P.A.(1) (+1 gol):** suma 10–16 puntos. Ahí aparece el valor de verdad.

## Resultados reales

Todo pick queda en [`registro/picks.csv`](registro/picks.csv) con su probabilidad **antes** del partido.
El historial completo, con cada error y la lección que dejó, está en [`HISTORIAL.md`](HISTORIAL.md).

![Calibración](docs/img/calibracion.png)

La simulación del plan de banco deja clara la regla de oro: **el mismo plan, sin valor, pierde.**

![Simulación del banco](docs/img/simulacion.png)

## Cómo usarlo

Necesitas **Python 3** y una clave gratis de [The Odds API](https://the-odds-api.com) (500 consultas al mes).

```bash
git clone https://github.com/alaskagood/parleys-metodo
cd parleys-metodo
```

Guarda tu clave (en Windows, una sola vez; luego abre otra terminal):

```bash
setx ODDS_API_KEY "tu_clave"
```

En Mac o Linux: `export ODDS_API_KEY="tu_clave"`.

### 1. Ver las patas con valor de hoy

```bash
python motor/momios.py --candidatos
```

Compara la probabilidad de Pinnacle contra la cuota de una casa blanda y lista solo las patas con valor.

### 2. Ver la tabla de precios justos de cada partido

```bash
python motor/momios.py --justos
```

Para cada mercado te da la probabilidad, la cuota justa y la **mínima** que debe pagar tu casa.

### 3. Armar los parleys del día con el monto a apostar

```bash
python motor/poisson.py --banco 1000 --dos "Partido A|Moneyline → Equipo|0.62|1.75|mls|ok" "Partido B|Total de Goles → Over 2.5|0.66|1.60|europa|ok"
```

Formato de cada pata: `partido|mercado|probabilidad|cuota de tu casa|liga|ok`
(`ok` = ya confirmaste las alineaciones).

### 4. Llevar tu registro

Anota cada apuesta en `registro/picks.csv` y corre:

```bash
python motor/calibracion.py
```

Te dice tu acierto real contra el prometido, tu ROI con prueba estadística (¿habilidad o suerte?) y tu banco.

### Otras herramientas

| Comando | Qué hace |
|---|---|
| `python motor/poisson.py --comparar "pinnacle:1.57,4.31,5.75" "casa1:1.55,4.05,5.40" "casa2:1.60,3.90,5.20"` | Compara casas y dice dónde conviene |
| `python motor/poisson.py --cuotas 1.57 4.31 5.75 --combo "1&over_1.5" --cuota-combo 1.95` | Valúa un "Crea tu apuesta" |
| `python motor/momios.py --guardar` y luego `--movimiento` | Detecta movimientos de línea (steam y alarma de amaño) |
| `python motor/poisson.py --prueba` | Autoprueba del motor |

## Archivos

| Archivo | Qué es |
|---|---|
| [`REGLAS.md`](REGLAS.md) | El método completo: reglas, filtros, plan de banco |
| [`HISTORIAL.md`](HISTORIAL.md) | Cada pick calificado y las lecciones (L1–L42) |
| `motor/poisson.py` | Motor de probabilidades, valor, Pago Anticipado y parleys |
| `motor/momios.py` | Momios de Pinnacle vía The Odds API |
| `motor/calibracion.py` | Calibración, ROI con prueba t, CLV y banco |
| `docs/` | La página web (GitHub Pages) |

## En el celular

![Vista en celular](docs/img/captura-celular.png)

## Licencia

MIT. Los nombres de casas de apuestas se mencionan solo como referencia; este proyecto no tiene relación con ellas.
