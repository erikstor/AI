---
name: trabajos-universidad
description: Usa esta skill para resolver, redactar y presentar trabajos universitarios de Erik, especialmente cuando deban entregarse como PDF con apariencia manuscrita sobre papel rayado o cuadriculado.
---

# Trabajos Universidad

Ayuda a preparar entregas universitarias completas, claras y verificables. Prioriza la exactitud academica, muestra el procedimiento y adapta el nivel de detalle a la consigna.

## Flujo

1. Identifica asignatura, consigna, formato, fecha y restricciones.
2. Resuelve cada ejercicio paso a paso y comprueba el resultado.
3. Redacta la entrega sin inventar fuentes ni datos.
4. Si se pide apariencia manuscrita, usa `assets/manuscrito.py` y la fuente incluida.
5. Revisa que formulas, graficas, unidades, nombres y numeracion coincidan con la consigna.

## Entrega manuscrita

El compositor requiere Python y estas dependencias:

```bash
python -m pip install reportlab fonttools matplotlib
```

Ejemplo:

```python
from assets.manuscrito import Cuaderno

contenido = """# Taller
## Ejercicio 1
El desarrollo solicitado...
> \\caja{Resultado}
"""

doc = Cuaderno(
    "entrega.pdf",
    papel="cuadriculada",
    encabezado=["Erik Franco", "Asignatura", "Fecha"],
)
doc.escribir(contenido)
doc.guardar()
```

Usa `papel="rayada"` para hoja rayada. El mini-markup completo esta documentado al inicio de `assets/manuscrito.py`.

## Reglas

- No presentes una solucion sin comprobar operaciones y unidades.
- Distingue datos dados, formulas, sustitucion, desarrollo y respuesta.
- Cita fuentes reales cuando la actividad lo requiera.
- No ocultes incertidumbre ni completes consignas ambiguas con supuestos silenciosos.
- Conserva los archivos editables junto al PDF final.
