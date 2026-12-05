# HISTORIAL Y APRENDIZAJE — Parleys Método

> **LA REGLA.** Antes de dar cualquier pronóstico nuevo, sin que el apostador lo pida:
> 1. Leer este archivo completo.
> 2. Buscar en la web cómo quedaron los partidos pendientes de abajo.
> 3. Escribir qué falló, separando **error de análisis** (leí mal) de **error de
>    precio** (leí bien, la cuota no pagaba) de **pick correcto que salió mal**
>    (pasa, y no se corrige).
> 4. Aplicar las lecciones acumuladas y *entonces* dar el análisis nuevo.
> 5. **Al final de la lista de cada deporte, armar el PARLEY SEGURO de ese
>    deporte**: patas, probabilidad combinada, cuota justa y cuota mínima. Si
>    ningún parley de ese deporte llega al umbral, decirlo y no inventarlo.
> 6. **SI NO ES SEGURO, NO SE DA. Punto.** Umbral: **70% o más** (**75% en Liga
>    MX**). Nada por debajo entra en la lista, ni como "valor", ni como
>    "moderado", ni como "arriesgado", ni como parley. Un deporte sin nada al
>    umbral se entrega vacío. Un día sin nada es una respuesta correcta.
>    - Los bloques de "valor no seguro", "parley medio" y "parley kamikaze"
>      quedan **eliminados** del formato a partir del 23/sep/2026.
>    - Un parley solo se entrega si la probabilidad **combinada** llega a 70%.
> 7. **Todo pick publicado se escribe ese mismo día en `registro/picks.csv`**
>    y se sube al tablero. Lo que no está en el registro no existe (L25).

---

## ESTADO ACTUAL (26/sep/2026)

| Métrica | Valor |
|---|---|
| Sencillos calificados | **23 de 26 = 88.5%** (probabilidad media prometida 75.9%) |
| Brier score | **0.113** (bajo 0.20 = bien calibrado) |
| Banda 70–75% | 8/11 = 72.7% · prometido 72.7% |
| Banda 75–80% | 14/14 = 100% · prometido 78.1% |
| Parleys | 1 de 2 |
| ROI | **sin medir**: no se ha anotado ninguna cuota tomada (L25) |
| Modelo vigente | **v4**: híbrido 50% mercado + 50% Poisson/Dixon-Coles |

**Lectura honesta:** el sistema va *conservador* (−12.6 pp: promete 76% y
acierta 88%), pero con 26 picks eso no permite subir ningún número. Ninguna
banda tiene 20 picks todavía. **No se toca nada** (L9).

> Nota de reconstrucción: el 26/sep se rehízo este archivo tras perder la cuenta
> anterior. El registro de la otra cuenta decía "19 de 21"; al recalificar con
> fuente todo lo publicado sale 23 de 26. El conteo que vale es el de
> `registro/picks.csv`, porque cada fila tiene marcador y fuente.

---

## LECCIONES ACUMULADAS (aplicar siempre)

**L1 — 22/sep/2026 · Verificación.** Antes de analizar la jornada N de una
competición, **buscar el resultado de los partidos de esa misma ronda que ya se
jugaron**, aunque sean de horas antes. El 22 de septiembre di picks para la
jornada 1 de Champions Femenil habiendo visto en el buscador que los cinco
partidos del día ya se habían jugado — y no pedí los resultados. **No fue un
error de modelo, fue no haber jalado un dato que tenía al alcance.**

**L2 — CORREGIDA el 23/sep/2026 · Grande vs chico.** La versión original decía
"techo de xG 2.2-2.5 en estos cruces, el valor está en el Under". **Quedó
desmentida al día siguiente: Servette 0-8 y Barcelona 5-2.** La versión correcta:
en grande-vs-chico la distribución de goles es **bimodal** — o goleada o
cerrojo — y no hay forma de saber cuál toca. **Apostar el RESULTADO (gana / no
pierde / doble oportunidad), nunca la línea de goles.** *Desde v4 el motor lo
marca solo (diferencia de xG ≥ 1.2 o razón ≥ 2.5 → goles en rojo).*

**L3 — 22/sep/2026 · Parleys.** Un parley etiquetado "seguro" con probabilidades
mal calibradas es la peor apuesta de todas: el error se multiplica. El "parley
seguro" del 23 pasó de 74.5% a 45.3% con solo corregir los xG. **Cada pata tiene
que estar calibrada contra resultados reales, no contra el prior.**

**L4 — 22/sep/2026 · Seguro ≠ valor.** Una apuesta al 95% a cuota 1.05 es segura
y es EV negativo. Marcar siempre por separado: probabilidad (seguridad) y cuota
mínima (valor).

**L5 — 22/sep/2026 · Props de jugador.** No dar anotador, tiros al arco o ponches
sin estadística verificada de la temporada en curso. Único verificado hasta hoy:
Salomón Rondón, 10 goles en 9 partidos del Apertura 2026.

**L6 — 23/sep/2026 · Liga BetPlay.** Liga de empates y marcadores bajos: `rho`
−0.06 y el valor en el **Under**, no en el ganador. *Confirmado después:
Medellín 1-1, Santa Fe 0-1 Cali, Nacional 1-1 Millonarios — los tres Under 3.5.*

**L7 — 23/sep/2026 · Parleys correlacionados.** Patas de **partidos distintos**.
Dos patas del mismo partido casi ninguna casa las combina, y cuando lo hace ya
descuenta la correlación.

**L8 — 23/sep/2026 · Las dos reglas juntas.** Umbral 70% + veto de cuota 1.30 =
solo sobreviven los picks donde **yo estoy más seguro que la casa**. Entregar
siempre la **cuota mínima** = `máx(1.30, cuota justa × 1.06)`.

**L9 — 23/sep/2026 · Prohibido sobrecorregir.** Cinco partidos NO son un cambio
de régimen. Para mover un parámetro estructural hacen falta **20+ partidos
comparables**. Con menos, mover **como máximo a la mitad** y marcarlo
provisional. Corregir de 3.50 a 2.25 por una tarde fue peor que no corregir.

**L10 — 23/sep/2026 · Patas de parley.** El parley de 3 patas de resultado ganó;
el de 4 se cayó por una pata de goles. **Parleys solo con mercados de resultado.**

**L11 — 23/sep/2026 · Fecha y hora del mismo día.** Puse Nacional vs Millonarios
el 23 y se jugaba el 24. Confirmar día y hora contra una fuente del día.

**L12 a L21 — perdidas con la cuenta anterior.** Su texto no se conservó. Lo que
sí quedó documentado de esa etapa se integró como reglas del sistema v4:
híbrido 50/50 mercado-modelo, media de Liga MX 2.90 (306 partidos), Brier y
bandas de calibración, flujo "analiza hoy" con capturas de momios y tablero
con semáforo. **No se reinventa su contenido.**

**L22 — sep/2026 · Integridad.** Antes de analizar un partido: (a) buscar
investigaciones de amaño o apuestas irregulares sobre los dos equipos;
(b) si la cuota del favorito cae **8 pp o más en 24 h sin noticia que lo
explique**, el partido se excluye; (c) **excluidas** Liga de Expansión y Liga
Premier (México); (d) en fútbol mexicano **no** se dan tarjetas, córners ni
"gol en el minuto X".

**L23 — sep/2026 · Liga MX estricta.** Umbral **75%** (no 70%) y **máximo una
pata de Liga MX por parley**.

**L24 — 26/sep/2026 · QB de los DOS equipos (NFL).** Packers ML al 73% perdió
35-14. Michael Penix Jr. fue nombrado titular de Atlanta el **lunes 21**, dos
días antes del pick, y yo proyecté contra el Atlanta de dos semanas con otro QB
(0-2, sin llegar a zona roja). **Error de análisis.** Ajuste: verificar el QB
confirmado **de ambos lados**; un QB que regresa de lesión es cambio de
régimen, y las semanas previas sin él no predicen nada. Aplica igual al
abridor rival en MLB y al portero rival en fútbol.

**L25 — 26/sep/2026 · El registro no vive en el chat.** Al perder la cuenta se
perdieron diez lecciones y el detalle de 21 picks. Ajuste: todo pick va a
`registro/picks.csv` **el mismo día**, con la **cuota tomada** (sin ella no hay
ROI ni CLV), y el repo se respalda en GitHub/OneDrive. Una lección que solo
existe en una conversación no existe.

**L26 — 26/sep/2026 · El mercado manda sin noticia.** El análisis v2 de la J10
declaró "+16 pp de edge" en Puebla X2 (60% del modelo contra ~43% del mercado).
Una ventaja así casi nunca existe; casi siempre es el modelo equivocado. Ajuste
v4: si el modelo se aparta **más de 8 pp** del mercado sin noticia verificada,
el mercado pesa **75%**, no 50%.

**L29 — 26/sep/2026 · Liga MX: revisar amaño partido por partido.** Pedido de
el apostador: la Liga MX tiene mucho partido comprado. L22 ya pedía buscar
investigaciones; ahora cada partido de Liga MX lleva una línea
`Integridad: limpio / FUERA — motivo` tras revisar antecedentes de los dos
clubes (3 años), árbitro, multipropiedad o partido sin nada en juego, y
movimiento de cuota. Cualquier bandera = fuera, no se baja el porcentaje.
Detalle en PROMPT_MAESTRO_V4 §4.1.

**L30 — 26/sep/2026 · Explotar un partido.** Pedido de el apostador: además del
parley, dar **todas** las apuestas que pasan el umbral en cada partido, no solo
la mejor. Se dan como **sencillos** (en parley sigue prohibido repetir partido,
L7). Como fallan juntas si el partido sale raro, el stake de todas las de un
mismo partido suma **máximo 3% del bank**. L2 sigue: en grande-vs-chico, nada
de goles. Cada una va como fila propia en `registro/picks.csv`. Ninguna es
"segura": son las de mayor probabilidad que el método encuentra.

**L31 — 26/sep/2026 · Umbral a 75%.** el apostador notó que todo lo que falló estaba
bajo 75%. Los datos lo confirman: banda 70–75% = 8/11 (72.7%, justo lo
prometido: falla 1 de cada 4 como debe), banda 75–80% = 14/14. Ajuste: umbral
**75% en todo**, **Liga MX 78%**, parley combinado **≥75%**. Provisional: la
banda 75–80% lleva 14 picks (se revisa a los 20, §3.1). Consecuencia honesta:
habrá menos picks y muchos días sin nada. **Cero errores no existe**: un 78%
falla 22 de cada 100 por definición; la meta es que lo prometido se cumpla y
que el ROI sea positivo.

---

## REGISTRO

### 22/sep/2026 (martes)
| Pick | Mercado | Mi prob | Resultado | Veredicto |
|---|---|---|---|---|
| Santa Fe vs Deportivo Cali | **NO APOSTAR** (volado 40/30/30) | — | **0-1** | abstención correcta |
| Medellín vs Jaguares | **NO APOSTAR** (sin datos) | — | **1-1** | abstención correcta |

**Champions Femenil J1 (no consultada a tiempo, L1):** Bayern 2-2 Man City ·
Inter 1-0 Häcken · Arsenal 1-0 Køge · Juventus 1-2 Benfica · Real Madrid 1-1 PSG.

### 23/sep/2026 — CALIFICADO: 14 de 15 sencillos · 1 de 2 parleys

**Champions Femenil J1 (miércoles): Servette 0-8 Lyon · Barcelona 5-2 Paris FC ·
Chelsea 1-0 Austria Wien · OH Leuven 0-0 Roma. 16 goles en 4 = 4.0 por partido.**

| Pick | Mi prob | Resultado | |
|---|---|---|---|
| Servette-Lyon: Más de 1.5 goles | 77.9% | 0-8 | ✅ |
| Servette-Lyon: Lyon marca 2+ | 70.2% | 0-8 | ✅ |
| Barcelona: Más de 1.5 goles | 78.0% | 5-2 | ✅ |
| Barcelona gana | 74.8% | 5-2 | ✅ |
| Chelsea: Más de 1.5 goles | 74.5% | 1-0 | ❌ análisis (L2) |
| Chelsea gana | 73.4% | 1-0 | ✅ |
| Leuven-Roma: Menos de 3.5 | 79.9% | 0-0 | ✅ |
| Leuven menos de 1.5 | 79.1% | 0-0 | ✅ |
| Roma doble oportunidad | 78.5% | 0-0 | ✅ |
| América: Menos de 3.5 goles | 77.9% | 1-0 | ✅ |
| América doble oportunidad | 75.9% | 1-0 | ✅ |
| Águilas menos de 1.5 | 75.4% | 1-0 | ✅ |
| Arizona-Colorado: Más de 6.5 carreras | 80% | 5-3 (8) | ✅ |
| Cleveland-Boston: Menos de 9.5 carreras | 72% | 0-1 (1) | ✅ |
| Cubs anotan 2+ carreras | 78% | 2 | ✅ |

| Parley | Prob | Resultado | |
|---|---|---|---|
| Champions A (3 patas, resultados) | 80.8% | Lyon ✅ Barça ✅ Chelsea ✅ | ✅ **GANA** |
| Champions B (4 patas, + Paris FC −1.5) | 71.0% | Paris FC marcó 2 | ❌ **PIERDE** (L10) |

**El error grande del día: sobrecorregí** (ver L9). Los xG originales ganaron en
2 de 4 partidos y los "corregidos" en los otros 2: ninguno era el correcto,
porque la distribución es bimodal (L2).

### 23/sep/2026 — MLS (calificado el 26/sep)
| Pick | Mi prob | Resultado | |
|---|---|---|---|
| Seattle doble oportunidad | 79.7% | 2-0 | ✅ |
| Seattle-RSL: Más de 1.5 goles | 79.6% | 2-0 | ✅ |
| Real Salt Lake menos de 1.5 goles | 71.7% | 2-0 | ✅ |

### 24/sep/2026 — CALIFICADO el 26/sep: 3 de 4
| Pick | Mi prob | Resultado | |
|---|---|---|---|
| Nacional-Millonarios: Menos de 3.5 | 79.9% | 1-1 | ✅ |
| Millonarios menos de 1.5 goles | 77.2% | 1-1 | ✅ |
| Nacional doble oportunidad | 76.5% | 1-1 | ✅ |
| Packers línea de dinero (NFL) | 73% | ATL 35-14 | ❌ **análisis** (L24) |

### 25/sep/2026 (viernes) — Liga MX J10 — CALIFICADO: 3 de 4
Picks de la lista del 23/sep (modelo v3). **Los cuatro quedaron por debajo del
umbral de 75% de Liga MX (L23): con las reglas de hoy no habrían entrado.**

| Pick | Mi prob | Resultado | |
|---|---|---|---|
| Monterrey doble oportunidad | 72.3% | Atlante 4-2 | ❌ varianza (y bajo umbral L23) |
| Atlante-Monterrey: Más de 1.5 | 70.7% | 4-2 | ✅ |
| Tijuana-Atlas: Más de 1.5 | 73.8% | 2-3 | ✅ |
| Tijuana-Atlas: No empate | 72.8% | 2-3 | ✅ |

Viernes de 11 goles en 2 partidos (5.5 por partido). **No se mueve la media de
Liga MX por esto**: son 2 partidos contra 306 (L9).

### 26/sep/2026 (sábado, 18:00) — revisión y análisis v4

**Resultados de hoy, sin picks en juego:** Cruz Azul 2-0 Toluca (el análisis
v2 lo había marcado SKIP: 35/36 con el mercado) · Chivas 0-1 Querétaro (en
vivo al consultar; el v2 tenía Querétaro X2 al 55%, que no llega al umbral).

**Chequeo de mis errores:**
- L5 (Rondón 10 goles) **se sostiene**: Fox Sports lo confirma tras la J9. Una
  fuente decía 8 porque estaba desactualizada. No fue convocado con Venezuela,
  así que juega hoy.
- Las previas tipo ClaroSports dan "porcentajes" que **no son momios**: ponían
  a Santos 45% y a Pachuca 22%, y los momios reales tienen favorito a Pachuca
  (2.62 contra 2.68). → **L27.**
- Casi confundo la semana 4 de NFL (1–5 oct) con el domingo 27, que es la
  semana 3. Verificado contra fecha (L11).

**L27 — 26/sep/2026 · Porcentaje de previa ≠ momio.** El lado "mercado" del
híbrido solo se alimenta de **cuotas reales** (captura de Draftea/Caliente o
casa citada). Los porcentajes de medios y "supercomputadoras" son modelos de
otros y no se usan como mercado.

**L28 — 26/sep/2026 · Con el híbrido, la seguridad casi nunca paga.** Al usar
momios reales, casi todo lo que pasa del umbral lo paga la casa por debajo de
la cuota mínima: el mercado ya sabe lo mismo que yo. El valor solo aparece
cuando el modelo **supera** al mercado con una razón verificada. Consecuencia:
la lista se sigue entregando, pero con la advertencia de que muchas no pasarán
la mínima en la app. Un día sin apuesta por precio es un día correcto.

**Picks v4 del fin de semana:** 6 pendientes en `registro/picks.csv`
Parley: NO HAY; el mejor (León 1X + Chiefs) da 70.5% y paga ~1.28 contra 1.50.

### 26/sep/2026 (sábado, 20:00) — revisión con las reglas nuevas
**Nada que calificar todavía:** México vs Colombia en juego (19:00); Santos-Pachuca
y Tigres-Puebla empiezan después de las 21:00; León-Juárez y Necaxa-América son el
domingo.

**Mejora aplicada:**
- **L31 hacia atrás:** con umbral 75% los 26 sencillos calificados habrían sido
  **15 de 15** (banda 75–80%: 14/14, 80%+: 1/1). Los 3 fallos estaban todos en
  70–75%. Muestra chica: se confirma con 20+ picks en la banda.
- **Retirado:** Tigres-Puebla Over 1.5 (77.6%) queda bajo el 78% de Liga MX.
  Estado `descartado`; no cuenta en el récord.
- **L29 aplicado a los pendientes de Liga MX:** Santos-Pachuca, León-Juárez y
  Necaxa-América: *Integridad: limpio (sin antecedentes localizados)*. Las
  investigaciones de 2026 son de Atlético Morelia, Liga Premier y Expansión, no
  de estos clubes.
- **Panel:** la pestaña Historial ahora muestra analizadas / ganadas / perdidas /
  pendientes.

### 26/sep/2026 (sábado) — CALIFICADO a las 23:30: 1 de 3
| Pick | Mi prob | Resultado | |
|---|---|---|---|
| México-Colombia: Under 3.5 | 77.7% | 1-1 | ✅ |
| Santos-Pachuca: Pachuca anota (Over 0.5) | 79.7% | Santos 1-0 (penal, 1T) | ❌ varianza |
| Santos-Pachuca: Over 1.5 | 81.7% | 1-0 | ❌ varianza |
| *Tigres-Puebla: Over 1.5 (retirado por L31)* | 77.6% | Puebla 1-0 | *habría perdido: L31 lo salvó* |

**Por qué varianza y no análisis:** el mercado pensaba igual (Betsson Over 2.5 a
1.65, Pachuca favorito 2.08). Un 1-0 de penal es ~10% de los resultados. Lo que
un aficionado sí habría visto: Santos llegaba con 2 victorias seguidas en casa. No
cambia el número, pero va en la lectura.

**L32 — 26/sep/2026 · Las del mismo partido fallan juntas.** Santos-Pachuca
sumó 2 fallos con un solo 1-0: las dos apuestas dependían de lo mismo (que
hubiera goles). Ajuste: se siguen listando todas (L30), pero **las de goles de un
mismo partido comparten un solo stake** (no se suman dos líneas de goles), y la
calibración también se lee por partido, no solo por pick.

**Vigilancia, Liga MX goles:** va 2 ✅ 2 ❌ (y Tigres, retirado, habría perdido).
La J10 del sábado fue de pocos goles (2-0, 0-1, 1-0, 0-1). Con **un fallo más**
en goles de Liga MX se cumplen los 3 de §3.1 y ese mercado sube a 80%. Hoy no se
toca (L9: 4 partidos no mueven una media de 306).

**L33 — 26/sep/2026 · Draftea es la casa, y dos parleys.** el apostador no usa
Betsson (paga muy poco); apuesta en Draftea. Ajuste: Pinnacle da la
probabilidad y la cuota mínima se compara contra **Draftea** (con capturas; sin
ellas, "entra solo si Draftea paga X"). Los parleys pasan a dos clases:
🎯 **seguro** (combinada ≥75%, stake hasta 2%) y 💰 **rendimiento** (≥60%, stake
1%, paga ~1.50–1.70). Los dos siguen siendo solo resultado, con partidos distintos,
máx. 1 Liga MX y máx. 3 patas (cada pata suma el margen de la casa). **La verdad
matemática:** seguro y alto pago no van juntos; un 65% falla 35 de cada 100. El de
rendimiento solo vale la pena si Draftea paga la mínima.

**L34 — 26/sep/2026 · Juntar muchas patas no mejora el parley.** el apostador
preguntó si conviene juntar muchos partidos, o de hasta 30 días, para que la
recompensa crezca. Cuenta con patas de Draftea a 1.15 que en realidad valen 84%:
2 patas pagan 1.32 y aciertan 70.6% (−7% esperado); 5 patas, 2.01 y 41.8% (−16%);
10 patas, 4.05 y 17.5% (−29%); 15 patas, 8.14 y 7.3% (−40%). La casa cobra su
margen **en cada pata**, así que cada partido que se agrega hace el parley más
caro, no mejor. Y a 30 días no hay alineaciones, lesiones ni forma que analizar.
Ajuste: parley de **máx. 3 patas** con partidos de las **próximas 48 h**. Quien
quiera más pago, que lo busque con patas que paguen más que su cuota justa, no
con más patas.

**Domingo 27 (momios frescos 23:30, Pinnacle + Betsson):** hay fecha FIFA, así
que no hay Europa, Brasil ni Argentina.
- León-Juárez Over 1.5: 80.8% → **78.4%** 🟡, mínima 1.35 (Betsson suele dar ~1.20).
- Necaxa-América Over 1.5: 78.3% → 76.6%, **retirado** (bajo 78%).
- **Nuevo:** Necaxa-América, América anota (Over 0.5): **80.1%** 🟢, mínima 1.32.
- NFL: Seahawks 76.4% paga 1.24, 49ers 75.3% paga 1.25, Chiefs 84.7% paga 1.15.
  Ninguno llega a su mínima. MLS (Columbus-Miami): no empate 77%, sin precio.
- 🎯 Parley seguro: NO HAY (lo mejor, León 1X + Chiefs, da 70.6%).
- 💰 Rendimiento A: León 1X + Chiefs ML, 70.6%, mín en Draftea **1.50**.
- 💰 Rendimiento B (sin Liga MX): Chiefs ML + Seahawks ML, 64.7%, mín en Draftea **1.64**.

### 27/sep/2026 (domingo) — MÉTODO v5 y calificación de la NFL

**Calificado (NFL, 11:00):** Chiefs 24-10 ✅ · Seahawks 31-33 ❌ (Washington
ganó con una intercepción devuelta a TD en el 4º cuarto).
- 💰 Rendimiento B (Chiefs + Seahawks, 64.7%): ❌ **varianza**. Un 76% falla 1
  de cada 4.
- 💰 Rendimiento A (León 1X + Chiefs): Chiefs ✅, sigue vivo con León (19:00).
  Es un parley v4; con v5 no se habría dado (León 1X a ~1.15 no tiene valor).

**L35 — 27/sep/2026 · Acertar no es ganar: se apuesta por VALOR.** el apostador pidió
mejorar la técnica tras el 1 de 3 del sábado. Investigué métodos con evidencia
(Kaunitz et al. 2017; Buchdahl; Whelan 2026 sobre parleys; T&C de Draftea) y
verifiqué yo mismo lo central. Lo que cambia:
1. **El precio de Pinnacle sin margen es la probabilidad** (método power). Mi
   "modelo" eran xG estimados a mano: con el 50/50 metía ruido. Ahora es alarma.
2. **Se decide por EV = prob × cuota de Draftea − 1**, no por el 75%. Un 80% a
   1.20 pierde 4% por apuesta; un 58% a 1.85 gana 7%. Sencillo: EV ≥ +3% (Liga
   MX +5%) y prob ≥ 50%.
3. **Pago Anticipado de Draftea** (verificado en su página): Moneyline prepartido
   que se cobra si el equipo llega a +2 goles (P.A.) o a +1 (P.A.(1)), también
   en parley. El motor lo calcula: P.A. suma 1-2 pp y **P.A.(1) suma 10-16 pp**.
   Mis números coinciden con los de la investigación, que los sacó por otro camino.
4. **Parley de valor:** 2-3 patas con valor propio cada una (el valor y el margen
   se multiplican), EV ≥ +5%, paga ≥ 1.80, prob ≥ 33%, stake ≤ 1%.
5. **Se mide lo que importa:** ROI con prueba t de Buchdahl y CLV en
   `calibracion.py`. Sin cuota tomada no hay ROI: **se anota siempre**.
Lo que NO sirve (investigado): "Crea tu apuesta" (Draftea cobra la
correlación), parleys largos, boosts chicos (10%) sobre 3+ patas, cashout.
**Límite honesto:** contra una sola casa y con capturas manuales, lo realista es
+2% a +5% de ROI. Van a salir rachas de fallos; el juez es la prueba t, no la
racha.

**Domingo 27, lo que queda (v5, Pinnacle 16:10):** todo condicionado a la
captura de Draftea.
- MLS · Columbus vs Inter Miami (17:00): Moneyline → Inter Miami **con P.A.(1)**,
  65.0%, mín 1.58.
- Liga MX · León vs Juárez (19:00): Moneyline → León **con P.A.(1)**, 74.3%, mín
  1.41 (con P.A. normal: 64.2%, mín 1.64). Over 1.5: 78.7%, mín 1.33.
- Liga MX · Necaxa vs América (21:10): Moneyline → América **con P.A.(1)**, 64.3%,
  mín 1.63. América anota: 82.1%, mín 1.30.
- 💰 Parley de valor: León P.A.(1) + Inter Miami P.A.(1), 48.3%, mín 2.17.
- Si el partido no dice P.A.(1), esos picks no aplican (se marcan descartados).

**L36 — 27/sep/2026 · Dos casas (Draftea y Caliente) y el resto de la
investigación aplicado.** el apostador apuesta en las dos. Verificado en caliente.mx:
Caliente también paga anticipado con **+2 goles** ("Resultado Final", prepartido,
sencillo o parley; no con momios mejorados ni cashout). El P.A.(1) de +1 gol es
**solo de Draftea**. Lo que se implementó:
1. **Line shopping:** `poisson.py --comparar` pone a Pinnacle contra las dos
   casas y dice dónde paga más y cuánto margen cobra cada una. Columna `casa` en
   el registro para medir el ROI por casa.
2. **Movimiento de líneas:** `momios.py --movimiento` (gratis, con las fotos de
   `--guardar`). +2 pp = steam: si la casa sigue con la cuota vieja, hay valor
   (los steamers tomados antes del cierre rindieron +6.7% en ligas inglesas).
   **Liga MX: +5 pp sin noticia = FUERA** (más estricto que el 8 pp de L22).
3. **"Crea tu apuesta":** `poisson.py --combo` saca la probabilidad conjunta con
   la matriz de marcadores; se juega solo si la cuota tiene valor (casi nunca).
4. **NFL:** números clave 3 y 7 (~15% y ~9% de los partidos), viento de 15+ mph
   → Under, esperar inactivos si el QB es duda. **MLB:** abridor confirmado;
   viento en Wrigley.
Primer caso real: a las 16:19 el motor detectó **steam en Denver** (47.2% → 50.0%
en 11 minutos). Si una de las dos casas sigue pagando 2.06+, tiene valor.
No se implementó (sin datos): peso del modelo por liga con backtest, tabla
completa de números clave de la NFL, ratings de tiros para totales.

### 27/sep/2026 (domingo) — CALIFICADO a las 22:10: 6 de 7 sencillos · 1 de 2 parleys
| Pick | Prob. | Resultado | |
|---|---|---|---|
| NFL · Moneyline → Denver Broncos (steam) | 50.0% | Broncos 30-26, TD a 47 s | ✅ |
| Liga MX · León-Juárez · Over 1.5 | 78.7% | 2-1 (75', 90+3', 90+9') | ✅ |
| Liga MX · Moneyline → León con P.A.(1) | 74.3% | León arriba 1-0 al 75' y ganó | ✅ |
| Liga MX · Necaxa-América · América anota | 82.1% | Martín al 40' | ✅ |
| MLS · Moneyline → Inter Miami con P.A.(1) | 65.0% | Columbus 2-1; Miami nunca fue arriba | ❌ varianza |
| Liga MX · Moneyline → América con P.A.(1) | 64.3% | Necaxa 2-1 al descanso | ⏳ |
| 💰 Rendimiento A (León 1X + Chiefs) | 70.6% | León ✅ · Chiefs ✅ | ✅ |
| 💰 Parley de valor (León P.A.(1) + Miami P.A.(1)) | 48.3% | León ✅ · Miami ❌ | ❌ varianza |

**Lo que confirma el método v5:**
- **El detector de steam funcionó a la primera.** Pinnacle subió a Denver de 47.2%
  a 50.0% a las 16:19; la noticia detrás era que **Puka Nacua no jugaba** con los
  Rams. Denver ganó. Así se ve la ventaja real: el mercado afilado se mueve por una
  noticia y la casa blanda tarda.
- **Revisión con v5 de los 6 fallos sencillos de la temporada:** Seattle (a 1.24
  con justa de 1.31), Santos-Pachuca Over 1.5 y Pachuca anota (pagaban menos de
  su mínima) **no habrían entrado** por falta de valor; Packers tampoco, porque
  Pinnacle ya tenía descontado el cambio de QB. Chelsea (v3) y Miami P.A.(1)
  sí habrían entrado: varianza.
- **CLV del domingo:** solo Miami tuvo foto de cierre (41 min antes): el mercado
  se movió 1.1 pp **en contra** del pick, y perdió. Un dato no dice nada; 40 sí.

**L37 — 27/sep/2026 · Candidata no es apuesta, y la calibración se lee por
partido.** Auditoría de errores del propio sistema:
1. **L32 prometía leer la calibración por partido y nunca se programó.** Ya está
   en `calibracion.py`: 19 partidos = 14 ganados, 3 perdidos y 2 mixtos. Santos-
   Pachuca fue UN partido perdido, no dos fallos.
2. **Se mezclaban candidatas con apuestas.** Miami P.A.(1) cuenta como fallo,
   pero nunca se confirmó que Draftea tuviera P.A.(1) en ese partido ni que el apostador
   lo apostara. Ajuste: el registro de "analizadas" calibra probabilidades; lo que
   de verdad se apostó es lo que tiene `cuota_tomada` (y `casa`), y solo eso da el
   ROI. El tablero muestra las dos cosas por separado.
3. **Los picks de Pago Anticipado se califican con el orden de los goles**, no con
   el marcador final (¿llegó el equipo a +1 / +2?). Tipo `pago_anticipado` para
   calibrar ese modelo aparte (va 1 de 2).
4. **CLV medible:** `momios.py --cierre` pone la cuota justa de la última foto de
   los 90 minutos previos al partido. Sin esa foto no hay CLV: cuando haya picks
   del día, la segunda foto (`--guardar`) se toma 60-90 min antes.

### 24/oct/2026 — L42: un solo banco de prueba
**L42 — 24/oct/2026 · Prueba con $1,000 imaginarios.** el apostador no reporta apuestas reales: yo
registro cada apuesta con su % del banco, sumo y resto. Un solo banco (`casa` = `sim-diario`,
"Banco de prueba"). Si el banco baja, se revisa el método hasta encontrar lo que gane.

### 24/oct/2026 — L41: siempre hay 2 parleys para apostar
**L41 — 24/oct/2026 · Todos los días se apuesta.** el apostador no quiere "no apostar": quiere ver crecer
los $1,000. Ajuste: siempre salen 🅰 y 🅱, y el **stake depende del valor**: FUERTE 10% (prob ≥55% y
EV ≥ +10%) · BUENO 5% (EV ≥ +5%) · CHICO 3% (EV ≥ 0) · MÍNIMO 2% (EV entre −5% y 0). Una pata con
EV peor que −5% se cambia por otra. Así, los días sin valor cuestan poco y los días con valor
pesan más. Honestidad: sin valor el banco no crece solo; el crecimiento viene de los días
BUENO/FUERTE (P.A.(1), steam). Hoy: 🅰 Philadelphia P.A. + Fluminense P.A. (2%), 🅱 Dallas P.A. +
Santos P.A. (3%), sencillo Dallas (3%, banco valor). el apostador pidió además **más parleys en días con
buenos partidos**: hasta 4 (los extra solo con EV ≥ 0 y patas distintas), tope diario 15%.

### 23/oct/2026 — calificado 20/oct y DIAGNÓSTICO (L40)
- Rol diario 20/oct: 🅰 City 5-1 + Roma 4-0 (Over 2.5 los dos) ✅ +$29 · 🅱 Napoli 4-3 + Liverpool
  4-3 ✅ +$43. **Banco rol diario: $1,072.** Rol valor: $1,000 (no apostó: sin valor).

**L40 — 23/oct/2026 · Diagnóstico: qué falla de verdad.** Datos de todo el registro:
| Grupo | Real | Prometido | |
|---|---|---|---|
| Sencillos | 29/35 = 82.9% | 75.0% | +7.8 pp (conservador) |
| Parleys | 5/10 = 50% | 59.1% | −9.1 pp |
| Parleys de 3+ patas | 1/2 | 75.9% | −25.9 pp |
| Sencillos Liga MX | 7/10 = 70% | 75% | −5 pp |
| Patas MLS con P.A.(1) | 1/4 | ~72% | 3 fallos |
| Patas Liga MX/Argentina con P.A.(1) | 4/4 | ~68% | |
Conclusiones: (1) **las probabilidades de los sencillos están bien** (Brier 0.149; si algo,
prometemos de menos). (2) **Lo que pierde son los parleys**: un fallo en una sola pata tira todo;
cada pata extra multiplica el error. (3) **MLS con P.A.(1) falló 3 veces** (Miami, Seattle,
Portland: cierre de temporada, empates y rotaciones). Ajustes (regla 3.1): **parleys de máximo 2
patas**; **MLS con P.A.(1) fuera de parleys** hasta 20 casos (como sencillo sí); en cierre de
temporada revisar motivación y rotaciones de cada pata (quién ya clasificó, quién descansa).

### 19/oct/2026 (lunes) — calificado 17/oct y arranca el ROL (L39)
- 🅰 17/oct (Seattle P.A.(1) + Nashville P.A.(1)): ❌. Nashville arriba 1-0 al 34' ✅; Seattle 1-1
  sin ir nunca arriba ❌. 🅱 (América P.A.(1) + Portland P.A.(1)): ❌. América 5-3 ✅; Portland 0-0 ❌.
  Varianza (una pata cada uno). No se apostaron. Patas de P.A.(1) en parleys: 5 de 7.

**L39 — 19/oct/2026 · Rol con dinero de mentira para probar el sistema.** el apostador pidió apostar
"en rol" para ver si funciona. Reglas del rol para que sea honesto:
1. **Cuotas reales de casa blanda** (Betsson vía API, margen parecido a Draftea/Caliente),
   no supuestas. Probabilidad = Pinnacle sin margen. En fútbol el Moneyline suma el P.A. de
   2 goles (lo dan Draftea y Caliente); **el P.A.(1) no se supone** si no está confirmado.
2. **Dos bancos de $1,000:** `sim-valor` (solo apuesta si las reglas v6 dan valor) y
   `sim-diario` (el plan original: 🅰 5% y 🅱 3% todos los días con lo mejor disponible,
   aunque no tenga valor). Así se mide si el filtro de valor gana más que apostar diario.
3. **Primer hallazgo:** con cuotas reales de casa blanda, para el martes 20 **ninguna pata tiene
   valor** (la mejor, Napoli con P.A., −0.2%). El margen de la casa se come la ventaja: el valor
   en México vive en las promociones (P.A.(1), boosts) y en líneas atrasadas (steam), no en
   las cuotas normales. `sim-valor` no apuesta el 20; `sim-diario` sí.
Herramienta: `momios.py --candidatos` (patas con valor contra la cuota real de casa blanda).

### 17/oct/2026 (sábado, 17:45) — calificado 16/oct y borrador del día
- 🅰 16/oct (Boca P.A.(1) + Necaxa-Atlas Over 1.5): **habría ganado** ✅ (Boca 2-1, arriba al
  49'; Atlas 2-0). No se confirmó si el apostador lo apostó: no mueve el banco.
- 🅰 hoy PRELIMINAR: Seattle P.A.(1) (81.8%) + Nashville P.A.(1) (67.4%) = 55.1%, mín 1.90,
  FUERTE con 2.00+. 🅱 PRELIMINAR: América P.A.(1) (62.3%) + Portland P.A.(1) (66.6%) =
  41.5%, mín 2.53. Todo depende de que Draftea marque P.A.(1); sin eso, no hay valor.

### 16/oct/2026 (viernes, 13:40) — primer análisis v6 (borrador)
- Integridad Liga MX (Necaxa-Atlas, Atlante-Pumas, Tijuana-Puebla): limpio (solo la
  investigación antimonopolio de la CNA, que no es de amaños).
- 🅰 **PRELIMINAR:** Boca Moneyline con P.A.(1) (73.1%) + Necaxa-Atlas Over 1.5 (79.0%)
  = 57.7%, mínima 1.82. FUERTE 10% si el combinado paga 1.91 o más. Falta: que Draftea
  marque P.A.(1) en Boca y las alineaciones (~17:30). Boca rota antes de la Sudamericana.
- 🅱 **NO HAY:** las patas con valor (Tijuana P.A.(1) 21:05, Mirassol P.A.(1) 17:00) no se
  pueden confirmar a tiempo en un solo parley. Regla nueva: patas a menos de 2 h.

### 16/oct/2026 — PLAN DE BANK v6 (L38)

**Pendiente cerrado:** Necaxa 2-4 América. América se puso 3-2 al 56', así que el
Moneyline con P.A.(1) **ganó** ✅. El 27/sep queda en 7 de 8 sencillos. Modelo de Pago
Anticipado: 2 de 3.

**L38 — 16/oct/2026 · Plan de bank: $1,000 → $2,000 con dos parleys al día.**
Propuesta de el apostador: dos parleys diarios, apostando 10% o 3% del presupuesto según
lo seguro que sea cada uno, y nada sin jugadores confirmados. Antes de programarlo
lo simulé (20,000 temporadas de 60 días, 2 parleys al día):

| Ventaja real | Stake | Duplica | Triplica | Cae < $300 | Mediana a 60 días |
|---|---|---|---|---|---|
| +8% | 10%/3% | 46.6% | 24.3% | 1.3% | $1,224 |
| +8% | 5%/3% | 28.3% | 6.7% | 0.0% | $1,281 |
| +3% | 10%/3% | 30.3% | 12.1% | 3.0% | $832 |
| +3% | 5%/3% | 14.0% | 2.3% | 0.2% | $1,020 |
| 0% | 10%/3% | 21.1% | 6.9% | 4.8% | $671 |
| −8% (sin valor) | 10%/3% | 5.1% | 0.8% | 14.5% | $492 |

Conclusión: **el plan puede duplicar el banco, pero solo si los parleys tienen valor
real**; el 10% fijo con poca ventaja hunde la mediana. Ajuste: el stake lo decide el
valor. FUERTE 10% (prob ≥ 55% y EV ≥ +10%), NORMAL 3% (EV ≥ +5%), si no, no se
apuesta. Freno a $700, alto a $500, tope 13% diario, retirar los $1,000 al llegar a
$2,000. Análisis en dos etapas: borrador 2-4 h antes y confirmación de jugadores 60-90
min antes. Herramientas: `poisson.py --banco N --dos ...` y `stake_mxn` en el registro
(el tablero muestra el banco).

### 26-27/sep/2026 — lo retirado
**Retirado por las reglas vigentes** (análisis v2 del 22/sep en
`pronosticos/2026-09-26_jornada10.md`): Puebla X2 (60.1%), Rondón anota (~57%),
Rosas Jr. por decisión (~47%) / ML (69%), Necaxa 1X (54.1%), Querétaro X2,
México 1X, Atlante 1X. **Todos por debajo de 70%: no se dan (Regla 6).** De la
lista del 23/sep, lo de Liga MX por debajo de 75% también queda fuera (L23).

**Lista v3, reemplazada a las 18:00 del 26/sep por la lista v4 con momios reales**
(ver arriba). Se deja como registro de lo que decía el modelo solo:

| Partido | Mercado | Modelo v3 | Mín |
|---|---|---|---|
| Santos vs Pachuca (sáb 21:05) | Pachuca marca 1+ | 79.1% | 1.34 |
| Santos vs Pachuca (sáb 21:05) | Más de 1.5 goles | 78.9% | 1.34 |
| León vs Juárez (dom 19:00) | No empate | 76.9% | 1.38 |
| León vs Juárez (dom 19:00) | Más de 1.5 goles | 75.6% | 1.40 |

**PARLEY LIGA MX: NO HAY** — máximo una pata de Liga MX (L23).
