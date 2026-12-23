# `datos/` · Los documentos del asistente

**Lo que el asistente puede leer.** Todo es inventado para el curso: no son tasas, tarifas ni normas reales de la Caja.

| | |
|---|---|
| **¿La necesito?** | Sí: la usan el cuaderno y los programas |
| **¿Tengo que hacer algo?** | No. Solo déjala en su sitio, dentro de la carpeta del repositorio |

## Archivos
| Archivo | Qué contiene | Trozos |
|---|---|---|
| `corpus/faq.md` | Preguntas frecuentes: cuentas, tarjetas, reclamos, horarios… | `faq-1` a `faq-9` |
| `corpus/politica_creditos.md` | Requisitos, montos, pagos anticipados y quién aprueba | `politica-1` a `politica-4` |
| `corpus/productos_ahorro.md` | Cuenta libre, plazo fijo, CTS y ahorro programado | `ahorro-1` a `ahorro-4` |
| `corpus/tarifario.md` | Lo que cuestan tarjetas, retiros, transferencias y constancias | `tarifario-1` a `tarifario-4` |
| `preguntas.json` | El examen: 14 preguntas y los trozos que deberían encontrarse en cada una | — |

En total son **21 trozos**, uno por sección.

## Cómo se usan
- **Para comprobar una respuesta:** si el asistente cita `[tarifario.md §Tarjeta de débito]`, abre `corpus/tarifario.md` y busca esa sección.
- **Para saber si funciona:** la evaluación compara lo que encuentra el buscador con lo que dice `preguntas.json`.

## Qué archivos se crean aquí
Al ejecutar `lab_s04_corpus.py` aparecen `trozos_300.json` (los trozos) y `emb_300.npy` (sus vectores).

## Si cambias un documento
Vuelve a ejecutar `lab_s04_corpus.py`, borra el índice (`chroma/` o `indice_local.json`) y vuelve a llenarlo. Si no, el asistente seguirá respondiendo con el texto antiguo.
Si añades o quitas secciones, los números de los trozos cambian y `preguntas.json` deja de coincidir.
