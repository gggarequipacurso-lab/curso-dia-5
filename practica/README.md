# `practica/` · Los programas completos

**Lo mismo que el cuaderno, en archivos `.py` que se ejecutan en la terminal.** Sirve para ver cómo queda todo junto.

| | |
|---|---|
| **¿La necesito?** | No para seguir la clase. Es para ampliar |
| **¿Qué usa?** | Chroma, guardado en una carpeta de tu portátil. No hace falta Docker |
| **¿Dónde se ejecuta?** | En la terminal, con el `.venv` activado |

## Archivos, en el orden en que se ejecutan
| Orden | Archivo | Qué hace |
|---|---|---|
| 1 | `lab_s04_corpus.py` | Corta los documentos en 21 trozos y calcula sus vectores. **Ejecútalo siempre primero** |
| 2 | `lab_s05_indice.py` | Llena el índice, compara las tres búsquedas y responde citando la fuente |
| 3 | `lab_s05_evaluacion.py` | Pone nota al asistente antes y después de una mejora |
| — | `rag.py` | Las funciones del asistente. **No se ejecuta solo**: lo usan los programas 2 y 3 |

## Pasos
Desde la carpeta de este repositorio:
```
cd practica
python lab_s04_corpus.py
python lab_s05_indice.py
python lab_s05_evaluacion.py
```

## Qué deberías ver
| Programa | Señal de que ha ido bien |
|---|---|
| `lab_s04_corpus.py` | `21 trozos` y, más abajo, `Guardados en … trozos_300.json y emb_300.npy` |
| `lab_s05_indice.py` | `Trozos en la colección: 21` y respuestas con su fuente entre corchetes |
| `lab_s05_evaluacion.py` | Una tabla con dos filas: la búsqueda de base y la mejorada. Es el que más tarda: hace muchas llamadas al modelo |

## Qué archivos se crean
| Archivo | Dónde |
|---|---|
| `trozos_300.json` y `emb_300.npy` | En `datos/` |
| `chroma/` (el índice) y `evaluacion_s05.csv` (las notas) | En esta carpeta |

El cuaderno y estos programas tienen índices separados: lo que hagas aquí no afecta al cuaderno.

## Si algo falla
| Síntoma | Arreglo |
|---|---|
| `FileNotFoundError: … trozos_300.json` | Ejecuta antes `lab_s04_corpus.py` |
| `KeyError: 'EMBEDDINGS_MODEL'` | No encuentra tu `.env`, o le falta esa línea |
| `ModuleNotFoundError` | El `.venv` no está activado, o faltan las librerías de hoy |
| Error 429 | La cuota es compartida: espera un minuto y repite |
