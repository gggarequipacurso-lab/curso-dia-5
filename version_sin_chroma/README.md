# `version_sin_chroma/` · La misma clase, sin instalar Chroma

**Alternativa a Chroma.** El índice es `almacen_local.py`, un archivo de Python de unas 100 líneas que puedes leer entero.

| | |
|---|---|
| **¿La necesito?** | Solo si Chroma no se instala en tu equipo, o si quieres ver por dentro cómo busca una base vectorial |
| **¿Qué cambia?** | La línea que crea la colección. Los ejercicios y las soluciones son los mismos |
| **¿Qué necesito?** | Lo del día 5 **menos `chromadb`**. Tampoco usa Docker |

> **Elige una versión.** O usas `cuaderno/` y `practica/` de la carpeta principal, o usas las de aquí. No hace falta hacer las dos.

## Archivos
| Archivo | Para qué |
|---|---|
| `cuaderno/codigo_sesion05_sin_chroma.ipynb` | **Abre este.** La clase completa, con una explicación más: cómo busca el almacén por dentro |
| `cuaderno/soluciones_sesion05_sin_chroma.ipynb` | Los ejercicios resueltos |
| `practica/almacen_local.py` | El almacén: guarda los trozos en un archivo y busca el más parecido. No se ejecuta solo |
| `practica/rag.py` | Las funciones del asistente. No se ejecuta solo |
| `practica/lab_s04_corpus.py`, `lab_s05_indice.py`, `lab_s05_evaluacion.py` | Los programas completos, para ampliar |

## Pasos para la clase
1. Instala lo de hoy sin Chroma: `python -m pip install ragas==0.4.4`
2. Abre `cuaderno/codigo_sesion05_sin_chroma.ipynb` con el kernel **Curso agentes (.venv)**.
3. Ejecuta las celdas **en orden**. Una de las primeras escribe `almacen_local.py`; sin ella, las siguientes fallan.

## Pasos para los programas
Desde la carpeta de este repositorio, con el `.venv` activado:
```
cd version_sin_chroma\practica
python lab_s04_corpus.py
python lab_s05_indice.py
python lab_s05_evaluacion.py
```

## Qué deberías ver
| Dónde | Sale |
|---|---|
| Cuaderno, «Crear la colección» | `0` la primera vez y `21` si ya la habías llenado |
| Cuaderno, «Subir los fragmentos con su vector» | `21` |
| `lab_s05_indice.py` | `Trozos en la colección: 21` |

## Qué cambia en el código
```python
# Con Chroma
chroma = chromadb.PersistentClient(path="./chroma")
col = chroma.get_or_create_collection("corpus", ...)

# Sin Chroma
from almacen_local import Coleccion
col = Coleccion("./indice_local.json")
```
Desde ahí todo es igual: `col.upsert`, `col.query`, `col.get`, `col.delete` y `col.count`.
Los filtros que entiende son los del curso: `{"tipo_documento": "tarifario"}` y `{"tipo_documento": {"$in": ["faq", "tarifario"]}}`.

## Qué archivos se crean
El índice, `indice_local.json`, en la carpeta desde la que ejecutas. Si cambias de modelo de embeddings, bórralo junto con `trozos_300.json` y `emb_300.npy`.

## Su límite
Compara la pregunta con todos los trozos, uno a uno. Con cientos o pocos miles va bien; con millones hace falta una base vectorial como Chroma.

## Si algo falla
| Síntoma | Arreglo |
|---|---|
| `ModuleNotFoundError: No module named 'almacen_local'` | No has ejecutado la celda que lo escribe. Ejecuta el cuaderno desde el principio |
| `FileNotFoundError: … trozos_300.json` | En los programas, ejecuta antes `lab_s04_corpus.py` |
| Resultados raros tras cambiar de modelo | Borra `indice_local.json`, `trozos_300.json` y `emb_300.npy`, y repite |
