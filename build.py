#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hipertrofia 4W · rodilla protegida — generador.

base.html = index.html de Rebuild Strong (v18), sin modificar. Se reutiliza su app completa
(navegación, propuesta de logs, «Aceptar y loguear todos», envío a Vita → BTWB vía Worker)
y solo se sustituyen los datos (`const P = [...];\n`), las claves de almacenamiento, el código
de sesión y los textos del programa. Cada replace va precedido de `assert a in s`.

Uso: python3 build.py            → index.html
"""
import json, re, sys

CAP = 50
OUT = sys.argv[1] if len(sys.argv) > 1 else "index.html"
WEEKS = [1, 2, 3, 4]
FECHAS = {1: "14–20 dic · Estocolmo", 2: "21–27 dic · Madrid desde el 22", 3: "28 dic–3 ene · Madrid", 4: "4–10 ene · Madrid"}
FASE = {1: "Introducción · RIR 2–3", 2: "Acumulación · RIR 1–2", 3: "Intensificación · RIR 1", 4: "Sobrecarga · RIR 0–1"}

# RIR por tipo de ejercicio y semana
RIR_BASIC = {1: "RIR 2–3", 2: "RIR 1–2", 3: "RIR 1", 4: "RIR 0–1"}
RIR_ISO = {1: "RIR 1", 2: "RIR 1", 3: "RIR 0–1", 4: "RIR 0"}
RIR_KNEE = {1: "RIR 3", 2: "RIR 2", 3: "RIR 2", 4: "RIR 1–2"}   # la rodilla nunca va al fallo

def kg(x):
    return (f"{x:g}").replace(".", ",")

# Básicos: (series×reps, carga) por semana
BENCH = {1: ("4×8", 90), 2: ("4×8", 92.5), 3: ("4×7", 95), 4: ("4×6", 97.5)}           # 1RM 125
PULLUP = {1: ("4×8", 10), 2: ("4×8", 12.5), 3: ("4×7", 15), 4: ("4×6", 17.5)}         # +37,5 1RM
DIP = {1: ("4×8", 15), 2: ("4×8", 17.5), 3: ("4×7", 20), 4: ("4×6", 22.5)}            # +45 1RM
RDL = {1: ("3×8", 115), 2: ("3×8", 120), 3: ("3×8", 125), 4: ("3×7", 130)}           # PM 180
HIPT = {1: ("4×10", 100), 2: ("4×10", 110), 3: ("4×10", 120), 4: ("4×8", 130)}

def pct(load, orm):
    return f"{round(load / orm * 100)}%"

# Técnicas de aislamiento en cuadrado latino (semana × sesión): mismos textos que v18 → el parser de logs las entiende
TECHS = ["myo", "parc", "drop", "match"]
TAG = {"myo": "MYO", "parc": "PARCIALES", "drop": "DROP", "match": "MATCH"}
NOTE = {
    "myo": "Myo-reps: la activación se queda a 1 rep del fallo; si una mini-serie no sale con 4, cierras ahí.",
    "parc": "Parciales en estiramiento: tras la última completa, sigue en la mitad de recorrido donde el músculo está estirado. Nunca en básicos ni en rodilla.",
    "drop": "Drop set: quita carga sin descanso (pin o polea). Fallo técnico en cada tramo, nunca con mala forma.",
    "match": "Myo-rep match: si necesitas más de 4 mini-series para igualar, baja la carga la próxima vez.",
}
def tech_line(t, rm):
    return {
        "myo": f"Myo-reps: activación 12–15 con carga de {rm}RM a RIR 1 + 4 mini-series de 4 · 15\" entre ellas",
        "parc": f"10–12 completas con carga de {rm}RM a RIR 0 + 6–8 parciales en la mitad estirada",
        "drop": f"12 con carga de {rm}RM → −25% → máx → −25% → máx",
        "match": f"Myo-rep match: 1×15–20 con carga de {rm}RM a RIR 1; 20\" y mini-series hasta igualar esas reps",
    }[t]
def T(w, i):
    return TECHS[(w - 1 + i) % 4]

KNEE_NOTE = ("Rodilla: rango sin dolor (≤3/10 durante la serie y nada peor a la mañana siguiente). "
             "Si se pasa, al día siguiente reduce rango o carga. Bajada controlada, sin rebotes ni bloquear arriba.")

def wu(t, m=5):
    return dict(kind="warmup", n="Calentamiento", t=t, min=m)

def mob(t, m=3):
    return dict(kind="mob", n="Movilidad post-sesión", t=t, min=m, note="Referencias: Pliability / GoWOD / The Ready State.")

def push_a(w):
    reps, l = BENCH[w]; t1, t2 = T(w, 0), T(w, 1)
    return dict(day="PSA", dayname="Push A · pecho + cuádriceps", focus="Banca · press inclinado · prensa · extensión de rodilla", blocks=[
        wu("3' Bike Erg suave + rotaciones externas con banda 2×12 + 2×10 flexiones + rampa de banca"),
        dict(kind="main", n="Superserie · Bench Press ⇄ Elevación lateral en polea a una mano", tag="SS · BÁSICO", min=15,
             t=f"4 rondas alternando · descanso 1:30 al cerrar la ronda\n"
               f"  A) Bench Press · {reps} @ {kg(l)} kg ({pct(l,125)}) · {RIR_BASIC[w]}\n"
               f"  B) Elevación lateral en polea a una mano · 12–15 con carga de 15RM a {RIR_ISO[w]}",
             note="Tu marca · BTWB: Bench Press 125 kg (test S16 v17). Rampa: 40% · 55% · 70% y primera serie.\n"
                  "La elevación lateral cae en el descanso de la banca: no alarga la sesión."),
        dict(kind="ss", n="Superserie · Press inclinado con mancuernas ⇄ Gemelo de pie en máquina", tag=f"ACC · {TAG[t1]}", min=10,
             t=f"3 rondas alternando · descanso 60\" al cerrar la ronda\n"
               f"  A) Press inclinado con mancuernas · 3×8–10 con carga de 10RM a {RIR_ISO[w]}\n"
               f"  B) Gemelo de pie en máquina · {tech_line(t1, 12)}",
             note="Banco a 30°. La técnica avanzada solo en el gemelo.\n" + NOTE[t1]),
        dict(kind="acc", n="Prensa de piernas · rango sin dolor", tag="RODILLA", min=9,
             t=f"3×12–15 con carga de 15RM a {RIR_KNEE[w]} · 90\" de descanso\nPies medios-altos en la plataforma, rango limitado a donde no haya dolor.",
             note=KNEE_NOTE),
        dict(kind="ss", n="Superserie · Extensión de rodilla en máquina ⇄ Extensión de tríceps en polea con cuerda", tag=f"ACC · {TAG[t2]}", min=8,
             t=f"3 rondas alternando · descanso 45\" al cerrar la ronda\n"
               f"  A) Extensión de rodilla en máquina · 3×12–15 con carga de 15RM a {RIR_KNEE[w]} · 2\" de pausa arriba\n"
               f"  B) Extensión de tríceps en polea con cuerda · {tech_line(t2, 15)}",
             note="Extensión de rodilla en el rango sin dolor; si molesta al final, recorta el recorrido de arriba, no el de abajo.\n" + NOTE[t2]),
        mob("Cadera: estiramiento de psoas en zancada (rodilla izquierda sobre cojín) 60\" por lado + pecho en puerta 60\""),
    ])

def pull_a(w):
    reps, l = PULLUP[w]; rr, rl = RDL[w]; t1, t2 = T(w, 2), T(w, 3)
    return dict(day="PLA", dayname="Pull A · dorsal + isquios", focus="Dominada lastrada · peso muerto rumano · remo · curl femoral", blocks=[
        wu("3' remo suave + 2×8 dominadas escapulares + bisagra con PVC 2×10 + rampa de peso muerto rumano"),
        dict(kind="ss", n="Superserie · Dominada estricta lastrada ⇄ Curl femoral sentado", tag="SS ANTAG", min=14,
             t=f"4 rondas alternando · descanso 1:30 al cerrar la ronda\n"
               f"  A) Dominada estricta lastrada · {reps} con +{kg(l)} kg · {RIR_BASIC[w]}\n"
               f"  B) Curl femoral sentado · 4×10–12 con carga de 12RM a {RIR_ISO[w]}",
             note="Tu marca · BTWB: dominada +37,5 kg (1RM). Escápula deprimida antes de tirar.\n"
                  "Curl femoral sentado: la flexión de rodilla con carga no te molesta; si cambia, para y avísame."),
        dict(kind="main", n="Peso muerto rumano · back-off de hipertrofia", tag="BISAGRA", min=11,
             t=f"{rr} @ {kg(rl)} kg ({pct(rl,180)}) · {RIR_BASIC[w]} · 2:00 de descanso",
             note="Tu marca · BTWB: Deadlift 180 kg. Rodillas con flexión suave y fija: toda la carga a la cadera.\n"
                  "Barra pegada a las piernas; la serie acaba cuando se pierde la lumbar neutra."),
        dict(kind="ss", n="Superserie · Remo con apoyo de pecho ⇄ Pájaros en máquina", tag=f"ACC · {TAG[t1]}", min=10,
             t=f"3 rondas alternando · descanso 60\" al cerrar la ronda\n"
               f"  A) Remo con apoyo de pecho · 3×10–12 con carga de 12RM a {RIR_ISO[w]}\n"
               f"  B) Pájaros en máquina · {tech_line(t1, 15)}",
             note=NOTE[t1]),
        dict(kind="acc", n="Curl inclinado con mancuernas", tag=TAG[t2], min=6,
             t=tech_line(t2, 12),
             note="Banco a 45°, codo detrás del cuerpo: máximo estiramiento del bíceps.\n" + NOTE[t2]),
        mob("Isquios: estiramiento en suelo con banda 60\" por lado + dorsal colgado de barra 2×30\""),
    ])

def push_b(w):
    reps, l = DIP[w]; t1, t2 = T(w, 1), T(w, 2)
    return dict(day="PSB", dayname="Push B · hombro + cuádriceps", focus="Fondos lastrados · press de hombro · hack squat · extensión de rodilla", blocks=[
        wu("3' Bike Erg suave + dislocaciones con banda 2×10 + 2×8 fondos sin lastre + rampa de press"),
        dict(kind="main", n="Superserie · Fondo estricto lastrado ⇄ Press de hombro sentado con mancuernas", tag="SS · BÁSICO", min=15,
             t=f"4 rondas alternando · descanso 1:30 al cerrar la ronda\n"
               f"  A) Fondo estricto lastrado · {reps} con +{kg(l)} kg · {RIR_BASIC[w]}\n"
               f"  B) Press de hombro sentado con mancuernas · 4×8–10 con carga de 10RM a {RIR_BASIC[w]}",
             note="Tu marca · BTWB: fondo lastrado +45 kg. Profundidad completa: hombro por debajo del codo.\n"
                  "Press de hombro con respaldo casi vertical; sin arquear la lumbar."),
        dict(kind="acc", n="Hack squat · rango sin dolor", tag="RODILLA", min=9,
             t=f"3×10–12 con carga de 12RM a {RIR_KNEE[w]} · 90\" de descanso\nPies altos en la plataforma, baja solo hasta donde no haya dolor. Sin rebote abajo.",
             note=KNEE_NOTE),
        dict(kind="ss", n="Superserie · Extensión de rodilla en máquina ⇄ Elevación lateral con mancuernas", tag=f"ACC · {TAG[t1]}", min=8,
             t=f"3 rondas alternando · descanso 45\" al cerrar la ronda\n"
               f"  A) Extensión de rodilla en máquina · 3×12–15 con carga de 15RM a {RIR_KNEE[w]} · 2\" de pausa arriba\n"
               f"  B) Elevación lateral con mancuernas · {tech_line(t1, 15)}",
             note="La técnica avanzada solo en la elevación lateral.\n" + NOTE[t1]),
        dict(kind="ss", n="Superserie · Extensión de tríceps sobre la cabeza en polea ⇄ Gemelo sentado", tag=f"ACC · {TAG[t2]}", min=9,
             t=f"3 rondas alternando · descanso 45\" al cerrar la ronda\n"
               f"  A) Extensión de tríceps sobre la cabeza en polea · {tech_line(t2, 12)}\n"
               f"  B) Gemelo sentado · 3×15–20 con carga de 20RM a {RIR_ISO[w]} · 2\" abajo",
             note=NOTE[t2]),
        mob("Hombro: estiramiento en puerta 60\" por lado + torácica sobre foam roller 2'", 4),
    ])

def pull_b(w):
    reps, l = HIPT[w]; t1, t2 = T(w, 3), T(w, 0)
    return dict(day="PLB", dayname="Pull B · espalda media + glúteo", focus="Remo en T · hip thrust · jalón · curl femoral · hiperextensión", blocks=[
        wu("3' remo suave + puente de glúteo 2×12 + band pull-apart 2×15 + rampa de hip thrust"),
        dict(kind="ss", n="Superserie · Remo en T con apoyo ⇄ Hip thrust con barra", tag="SS · BÁSICO", min=15,
             t=f"4 rondas alternando · descanso 1:30 al cerrar la ronda\n"
               f"  A) Remo en T con apoyo · 4×8–10 con carga de 10RM a {RIR_BASIC[w]}\n"
               f"  B) Hip thrust con barra · {reps} @ {kg(l)} kg · {RIR_BASIC[w]} · 1\" de pausa arriba",
             note="Hip thrust: tibias verticales arriba; la rodilla no trabaja, la cadera sí. Guía de carga: ajústala al RIR."),
        dict(kind="ss", n="Superserie · Jalón al pecho agarre neutro ⇄ Curl femoral tumbado", tag=f"ACC · {TAG[t1]}", min=10,
             t=f"3 rondas alternando · descanso 60\" al cerrar la ronda\n"
               f"  A) Jalón al pecho agarre neutro · 3×10–12 con carga de 12RM a {RIR_ISO[w]}\n"
               f"  B) Curl femoral tumbado · {tech_line(t1, 12)}",
             note=NOTE[t1]),
        dict(kind="ss", n="Superserie · Hiperextensión 45° con disco ⇄ Face pull", tag="ACC", min=7,
             t=f"3 rondas alternando · descanso 45\" al cerrar la ronda\n"
               f"  A) Hiperextensión 45° con disco · 3×12–15 con 10–20 kg a {RIR_ISO[w]}\n"
               f"  B) Face pull · 3×15 con carga de 20RM a RIR 1",
             note="Hiperextensión con la espalda redondeada ligeramente y empuje de glúteo: énfasis en glúteo, no en lumbar."),
        dict(kind="ss", n="Superserie · Curl predicador con barra EZ ⇄ Curl martillo en polea con cuerda", tag=f"ACC · {TAG[t2]}", min=7,
             t=f"3 rondas alternando · descanso 45\" al cerrar la ronda\n"
               f"  A) Curl predicador con barra EZ · {tech_line(t2, 12)}\n"
               f"  B) Curl martillo en polea con cuerda · 3×12 con carga de 12RM a {RIR_ISO[w]}",
             note=NOTE[t2]),
        mob("Glúteo: paloma en banco 60\" por lado + dorsal colgado de barra 2×30\"", 4),
    ])

def cardiac(w):
    return dict(day="CDO", dayname="Opcional · Cardiac Output", focus="Bike Erg 45' en Zona 2 · solo si la rodilla lo tolera", blocks=[
        wu("5' de Bike Erg progresivos subiendo pulsaciones hasta 125 ppm"),
        dict(kind="cond", sys="co", n="Cardiac Output · Bike Erg continuo", tag="CO · OPCIONAL", min=45,
             t="45' de Bike Erg a 125–145 ppm · techo 150 ppm · cadencia 85–95 rpm · ≈420–430 m/min\nDebes poder hablar en frases completas.",
             note="Banda Polar al pecho: las zonas se controlan por pulsaciones, no por sensaciones.\n"
                  "Rodilla: primera vez en bici con la lesión. Sillín algo más alto de lo habitual; si duele más de 3/10, corta y anótalo.\n"
                  "Tu marca · BTWB: Bike Erg en Zona 2 ≈420–430 m/min."),
    ])

P = []
for w in WEEKS:
    sess = [push_a(w), pull_a(w), push_b(w), pull_b(w), cardiac(w)]
    for s in sess:
        s["total"] = sum(b["min"] for b in s["blocks"])
        s["work"] = sum(1 for b in s["blocks"] if b["kind"] not in ("warmup", "mob"))
    P.append(dict(week=w, block=w, blocklabel=f"{FASE[w]} · {FECHAS[w]}", sessions=sess))

# ── validaciones de contenido ──
for wk in P:
    for s in wk["sessions"]:
        assert s["total"] <= CAP, (wk["week"], s["day"], s["total"])
        txt = json.dumps(s, ensure_ascii=False).lower()
        for banned in ("back squat", "front squat", "sentadilla", "zancada", "bulgarian", "step-up", "goblet"):
            assert banned not in txt.replace("zancada (rodilla izquierda", ""), (wk["week"], s["day"], banned)
    assert [s["day"] for s in wk["sessions"]] == ["PSA", "PLA", "PSB", "PLB", "CDO"]
# los ejercicios de rodilla solo pueden ser prensa, hack squat y extensión de rodilla, nunca con técnicas al fallo
for wk in P:
    for s in wk["sessions"]:
        for b in s["blocks"]:
            for line in b.get("t", "").split("\n"):
                if re.search(r"Prensa|Hack squat|Extensión de rodilla", line + b["n"]) and ("A)" in line or b["kind"] == "acc"):
                    if "Extensión de rodilla" in line or b["kind"] == "acc":
                        assert not re.search(r"parciales|−25%|Myo", line), line

DATA = json.dumps(P, ensure_ascii=False)
assert "</script" not in DATA.lower()

# ── sustituciones sobre base.html (Rebuild Strong v18, sin modificar) ──
s = open("base.html", encoding="utf-8").read()
i = s.find("const P = "); j = s.find("];\n", i) + 3
assert i > 0 and j > i
s = s[:i] + "const P = " + DATA + ";\n" + s[j:]

def rep(a, b, count=1):
    global s
    assert a in s, a[:80]
    assert s.count(a) == count, (a[:80], s.count(a))
    s = s.replace(a, b)

rep('<meta name="apple-mobile-web-app-title" content="12W v18">', '<meta name="apple-mobile-web-app-title" content="Hipertrofia 4W">')
rep("<title>Programa 12 Semanas · v18</title>", "<title>Hipertrofia 4W · rodilla protegida</title>")
rep("const CAP = 75;", f"const CAP = {CAP};")
rep('localStorage.getItem("p12w-v18")', 'localStorage.getItem("h4w-rodilla")')
rep('localStorage.setItem("p12w-v18", JSON.stringify(done))', 'localStorage.setItem("h4w-rodilla", JSON.stringify(done))')
rep('const LOGS_KEY="p12w-v18-logs-v1", OUTBOX_KEY="p16w-vita-outbox"', 'const LOGS_KEY="h4w-rodilla-logs-v1", OUTBOX_KEY="h4w-vita-outbox"')
rep('const DAYS=["LUN","MAR","MIE","JUE","VIE","SAB","DOM"];', 'const DAYS=["PSA","PLA","PSB","PLB","CDO"];')
rep('return `P18W${String(n).padStart(2,"0")}S${DAYS.indexOf(day)+1}`;', 'return `H4W${String(n).padStart(2,"0")}S${DAYS.indexOf(day)+1}`;')
rep('`Rebuild Strong · ${code} · Semana ${n}', '`Hipertrofia 4W · ${code} · Semana ${n}')
rep('program:"Programa 12 Semanas v18"', 'program:"Hipertrofia 4W · rodilla protegida"')
rep('const APP_BUILD="v18 · envío 2026-11-26";', 'const APP_BUILD="H4W v1 · 2026-12-13";')
rep('const mf={name:"Programa 12 Semanas v18",short_name:"12W v18"', 'const mf={name:"Hipertrofia 4W",short_name:"Hipertrofia 4W"')
rep("[0,25,50,75].forEach", "[0,10,20,30,40,50].forEach")
rep('tt.textContent="Programa 12 Semanas"; back.style.display="none";', 'tt.textContent="Hipertrofia 4W"; back.style.display="none";')

# portada: cabecera
a = s.find("let h=`<h1>Conjugado-Powerbuilding · ESD</h1>"); b = s.find('<div class="sec">Progreso')
assert 0 < a < b
s = s[:a] + """let h=`<h1>Hipertrofia · rodilla protegida</h1>
  <p class="sub">4 semanas · 14 dic 2026 → 10 ene 2027 · Push / Pull ×2 + Cardiac Output opcional · días flexibles · tope de 50 minutos.<br>
  Objetivo: <b>masa muscular</b> sin sentadillas. Cuádriceps solo con prensa, hack squat y extensión de rodilla en el rango sin dolor. Sin semana de descarga.</p>
  <div class="badges">
    <span class="badge">Banca <b>125</b></span><span class="badge">PMuerto <b>180</b></span>
    <span class="badge">Dom.lastr <b>+37,5</b></span><span class="badge">Fondo lastr <b>+45</b></span>
    <span class="badge">Peso <b>93</b></span><span class="badge">Rodilla izq. <b>≤3/10</b></span>
  </div>
  """ + s[b:]

# portada: secciones informativas
a = s.find('<div class="sec">Mesociclos</div>'); b = s.find("Apple Health hasta 03/08/2026 · BTWB hasta 05/11/2026</div>`;")
assert 0 < a < b
b = b + len("Apple Health hasta 03/08/2026 · BTWB hasta 05/11/2026</div>`;")
s = s[:a] + """<div class="sec">Semanas · sin descarga</div>
  <div class="card"><div class="pad legend">
    <div><span class="dot b1"></span>S1 · Introducción (14–20 dic, Estocolmo) · básicos RIR 2–3 · tantea el rango de la rodilla</div>
    <div><span class="dot b2"></span>S2 · Acumulación (21–27 dic, Madrid desde el 22) · RIR 1–2 · +2,5 kg en básicos</div>
    <div><span class="dot b3"></span>S3 · Intensificación (28 dic–3 ene) · RIR 1 · menos reps, más carga</div>
    <div><span class="dot b4"></span>S4 · Sobrecarga (4–10 ene) · RIR 0–1 · después, vuelta a Rebuild Strong</div>
  </div></div>
  <div class="sec">Orden y días · flexibles</div>
  <div class="card"><div class="pad legend">
    <div><span class="dot" style="background:var(--main)"></span>Orden fijo: Push A → Pull A → Push B → Pull B. El día lo eliges tú (festivos 24, 25, 31 dic y 1 ene)</div>
    <div><span class="dot" style="background:var(--co)"></span>Cardiac Output opcional: 45' en Bike Erg cualquier día libre, nunca el mismo día que un Push</div>
    <div><span class="dot" style="background:var(--dim2)"></span>Nunca dos días de Push seguidos: la rodilla necesita 48 h entre sesiones de cuádriceps</div>
  </div></div>
  <div class="sec">Rodilla izquierda · reglas</div>
  <div class="card"><div class="pad legend">
    <div><span class="dot" style="background:var(--hri)"></span>Sin sentadillas, zancadas, búlgaras ni step-ups. Cuádriceps: prensa, hack squat y extensión de rodilla</div>
    <div><span class="dot" style="background:var(--thr)"></span>Dolor ≤3/10 durante la serie y nada peor a la mañana siguiente. Si se pasa: menos rango o menos carga</div>
    <div><span class="dot" style="background:var(--vo2)"></span>La rodilla nunca va al fallo: ni myo-reps, ni drops, ni parciales en ejercicios de rodilla (RIR mínimo 1–2)</div>
    <div><span class="dot" style="background:var(--dim2)"></span>Si se bloquea, falla o se inflama: para y que la vea un fisio antes de seguir cargándola</div>
  </div></div>
  <div class="sec">Hipertrofia · rotación de técnicas</div>
  <div class="card"><div class="pad legend">
    <div><span class="dot b1"></span>Aislamientos en cuadrado latino: myo-reps · parciales en estiramiento · drop set · myo-rep match</div>
    <div><span class="dot b2"></span>Cada técnica cambia de ejercicio cada semana: el mismo músculo no repite técnica</div>
    <div><span class="dot b3"></span>Básicos (banca, dominada y fondos lastrados, peso muerto rumano, hip thrust) a RIR 0–3 según la semana, nunca con técnicas</div>
    <div><span class="dot b4"></span>Superseries de bloques no competitivos para caber en 50'</div>
  </div></div>
  <div class="sec">Masa muscular limpia · Navidad</div>
  <div class="card"><div class="pad legend">
    <div><span class="dot b1"></span>Proteína 1,8–2,2 g/kg (≈170–200 g/día) en 4 tomas, también en las comidas de fiesta</div>
    <div><span class="dot b2"></span>Superávit pequeño (~250–300 kcal). Pésate 3 mañanas por semana y usa la media</div>
    <div><span class="dot b3"></span>Creatina 5 g/día, también los días sin entreno</div>
  </div></div>
  <div class="foot">Hipertrofia 4W · rodilla protegida · v1<br>
  Anclas: test S16 v17 · Banca 125 · PMuerto 180 · dominada +37,5 · fondo +45<br>
  Logs → Vita → BTWB, igual que en Rebuild Strong</div>`;""" + s[b:]

# portada: la rejilla de semanas sigue funcionando (w.block 1–4 → colores b1–b4)
open(OUT, "w", encoding="utf-8").write(s)

# ── checks del HTML ──
h = open(OUT, encoding="utf-8").read()
m = re.search(r"const P = (\[.*?\]);\n", h, re.S)
P2 = json.loads(m.group(1))
checks = [
    ("4 semanas", len(P2) == 4),
    ("5 sesiones/semana (4 + CO opcional)", all(len(w["sessions"]) == 5 for w in P2)),
    ("≤50' todas", all(x["total"] <= CAP for w in P2 for x in w["sessions"])),
    ("claves propias de localStorage", "p12w-v18" not in h and "p16w-vita-outbox" not in h),
    ("código H4W", "H4W${" in h and "P18W" not in h),
    ("envío a Vita intacto", "rebuild-strong-vita.eljugon.workers.dev" in h and "rebuild-strong.btwb-log-batch/v1" in h),
    ("sin restos de v18 en portada", "Conjugado-Powerbuilding" not in h),
]
ok = True
for n, c in checks:
    print(("✓" if c else "✗"), n); ok &= c
for w in P2:
    print(f"S{w['week']}: " + " · ".join(f"{x['day']} {x['total']}'" for x in w["sessions"]))
print("Tamaño:", round(len(h) / 1024), "KB")
sys.exit(0 if ok else 1)
