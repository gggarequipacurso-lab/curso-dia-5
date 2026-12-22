# Día 5 sin Chroma · el índice vectorial en Python puro

Es **la misma sesión 5**, con una sola diferencia: en lugar de instalar Chroma, el índice vectorial es
`almacen_local.py`, un archivo de unas 100 líneas de Python que no necesita ninguna librería.
Sirve si Chroma no se puede instalar en tu equipo (proxy, permisos, compilador) o si quieres ver
**por dentro** cómo funciona una base vectorial.

| Archivo | Qué es |
|---|---|
| `cuaderno/codigo_sesion05_sin_chroma.ipynb` | El cuaderno de la sesión. Tiene una diapositiva más, «cómo busca el almacén por dentro», y una celda que escribe `almacen_local.py` |
| `cuaderno/soluciones_sesion05_sin_chroma.ipynb` | El mismo cuaderno con los ejercicios resueltos |
| `practica/almacen_local.py` | El almacén: guarda los trozos en un JSON y busca comparando la pregunta con todos |
| `practica/rag.py` | El asistente completo, igual que el de Chroma salvo las tres líneas que crean la colección |
| `practica/lab_s04_corpus.py`, `lab_s05_indice.py`, `lab_s05_evaluacion.py` | Los mismos programas de la carpeta `practica/` principal |

**Qué cambia respecto a Chroma.** Solo la línea que crea la colección:

```python
# Con Chroma
col = chromadb.PersistentClient(path="./chroma").get_or_create_collection("corpus", ...)
# Sin Chroma
from almacen_local import Coleccion
col = Coleccion("./indice_local.json")
```

`Coleccion` tiene los mismos métodos que una colección de Chroma (`upsert`, `query`, `get`, `delete` y `count`)
y devuelve lo mismo, así que el resto del código, los ejercicios y las soluciones son idénticos.
Entiende los filtros que usa el curso: igualdad (`{"tipo_documento": "tarifario"}`) y varios valores (`{"$in": [...]}`).

**Su límite.** Para buscar compara la pregunta con todos los trozos. Con cientos o pocos miles es instantáneo;
con millones hace falta una base vectorial con índice, como Chroma o un buscador gestionado.

## Cómo usarlo
1. No instales `chromadb`. El resto de librerías son las del día 5 (`ragas` incluida).
2. Abre el cuaderno con el kernel **.venv** y ejecuta las celdas en orden. La celda que escribe `almacen_local.py`
   va justo después de la diapositiva «Sin Chroma: cómo busca el almacén por dentro».
3. Para los programas completos, con el `.venv` activado:
```
cd version_sin_chroma\practica
python lab_s04_corpus.py
python lab_s05_indice.py
python lab_s05_evaluacion.py
```
El índice queda en `indice_local.json`. Si cambias de modelo de embeddings, bórralo y vuelve a indexar.
