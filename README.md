# Hipertrofia 4W · rodilla protegida

Mesociclo de hipertrofia de 4 semanas (14 dic 2026 → 10 ene 2027), separado de Rebuild Strong.
Push / Pull ×2 + Cardiac Output opcional, días flexibles, tope de 50' por sesión, sin sentadillas:
el cuádriceps solo se trabaja con prensa, hack squat y extensión de rodilla en el rango sin dolor.

## Cómo funciona

- `base.html` es el `index.html` de Rebuild Strong (v18) **sin modificar**. `build.py` sustituye solo los
  datos (`const P = [...];`), las claves de `localStorage`, el código de sesión y los textos, con un
  `assert` antes de cada replace. El resultado es `index.html`.
- Se mantiene todo lo de Rebuild Strong: marcar la sesión como hecha, **Propuesta de logs · BTWB**,
  edición de cargas y reps reales y **Aceptar y loguear todos** → envío del lote al Worker de Vita
  (`rebuild-strong-vita.eljugon.workers.dev`) → BTWB. Contrato: `rebuild-strong.btwb-log-batch/v1`.
- Código de sesión: `H4W{semana}S{n}` (S1 Push A · S2 Pull A · S3 Push B · S4 Pull B · S5 Cardiac Output).
- Claves propias (`h4w-rodilla`, `h4w-rodilla-logs-v1`, `h4w-vita-outbox`): no se mezclan con Rebuild
  Strong aunque las dos apps compartan el origen `eljugon.github.io`.

## Build y validación

```
python3 build.py          # genera index.html y valida tiempos, contenido y sustituciones
```

## Publicar

GitHub Pages desde `main` (raíz). El Worker solo acepta CORS desde `https://eljugon.github.io`, así que
el envío a Vita funciona desde Pages, no desde `localhost`.

En el iPhone: Safari → `https://eljugon.github.io/<repo>/` → Compartir → Añadir a pantalla de inicio.
