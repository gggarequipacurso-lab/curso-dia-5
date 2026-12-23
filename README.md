# Día 5 · RAG empresarial con Chroma

Programa **Desarrollo de Agentes de IA y Automatización Inteligente** · Caja Arequipa

Hoy construimos un asistente que responde solo con los documentos de la entidad y cita la fuente, y medimos si de verdad funciona.

## ¿Qué parte uso?

| Si quieres… | Usa | ¿Hace falta? |
|---|---|---|
| **Seguir la clase y hacer los ejercicios** | [`cuaderno/`](cuaderno/) | **Sí, empieza aquí** |
| Ver los programas completos, en la terminal | [`practica/`](practica/) | No, es para ampliar |
| Leer los documentos que consulta el asistente | [`datos/`](datos/) | Ya está lista: no hay que tocarla |
| Hacer la clase **sin instalar Chroma** | [`version_sin_chroma/`](version_sin_chroma/) | Solo si Chroma no se instala, o por curiosidad |
| Usar Chroma como servidor, **con Docker** | [`chroma_docker/`](chroma_docker/) | Solo si ya tienes Docker |

Cada carpeta tiene su `README.md`: para qué sirve, los pasos, qué deberías ver y qué hacer si falla.

## Qué hay en este repositorio

| Archivo | Qué es |
|---|---|
| `cuaderno/codigo_sesion05.ipynb` | El código de las diapositivas, listo para ejecutar, y los laboratorios con celdas para resolverlos |
| `cuaderno/soluciones_sesion05.ipynb` | El mismo cuaderno con los ejercicios resueltos. Míralo después de intentarlo |
| `practica/lab_s04_corpus.py` | De la sesión 4: genera `trozos_300.json` y `emb_300.npy`. **Ejecútalo primero** |
| `practica/rag.py` | El asistente completo en un archivo: colección en Chroma, las tres búsquedas, la reordenación y `responder()` con fuentes |
| `practica/lab_s05_indice.py` | Para ampliar: el laboratorio 1 en un programa, explicado paso a paso (índice, búsquedas y respuestas con cita) |
| `practica/lab_s05_evaluacion.py` | Para ampliar: el laboratorio 2 en un programa, explicado paso a paso (precisión, exhaustividad y fidelidad, antes y después de una mejora) |
| `datos/corpus/` | Los cuatro documentos de la sesión 4 |
| `datos/preguntas.json` | 14 preguntas con los fragmentos que deberían recuperarse |
| `chroma_docker/` | **Opcional, si tienes Docker**: `docker-compose.yml` para usar Chroma como servidor. Lee su `README.md` |
| `version_sin_chroma/` | **La misma sesión sin Chroma**: el índice vectorial es `almacen_local.py`, Python puro, sin instalar nada. Lee su `README.md` |
| `.env.example` | Las variables que necesita tu `.env`, sin valores |
| `requirements_ejemplo.txt` | Todas las librerías usadas hasta hoy, con versiones fijadas |

> Este repositorio es de consulta. Tu trabajo lo haces en **tu propia carpeta**, la que creaste el día 1.

## Antes de empezar (Windows)

**1 · Descarga el material.** En esta página: **Code > Download ZIP**. Descomprímelo dentro de `C:\cursos\curso-agentes`.

**2 · Activa tu entorno** e instala lo nuevo
```
cd C:\cursos\curso-agentes
code .
.venv\Scripts\Activate.ps1
python -m pip install chromadb==1.5.9 ragas==0.4.4
python -m pip freeze > requirements.txt
```

**3 · Revisa tu `.env`.** Es el de la sesión 4. Compáralo con `.env.example` por si falta alguna variable. La primera celda del cuaderno debe decir `Entorno listo`.

### Errores típicos
| Síntoma | Arreglo |
|---|---|
| `FileNotFoundError: trozos_300.json` | Ejecuta antes `lab_s04_corpus.py` |
| Chroma se queja de la dimensión de los vectores | El índice se creó con otro modelo de embeddings: borra la carpeta `chroma/` y vuelve a indexar |
| La respuesta no trae fuentes | Refuerza la instrucción de citar y añade un ejemplo |
| RAGAS tarda o da error 429 | Hace muchas llamadas al modelo: mide con menos preguntas o espera |
| `ModuleNotFoundError` de una librería | Kernel equivocado (*Select Kernel* > **Curso agentes (.venv)**) o instalada sin el `.venv` activado |
| VS Code pide instalar `ipykernel` en «Python 3.1x» (*Running cells with … requires the ipykernel package*) | No instales nada: está usando otro Python. Pulsa el nombre del kernel (arriba a la derecha) > *Select Another Kernel* > *Jupyter Kernel* > **Curso agentes (.venv)** (o *Python Environments* > `.venv`) |

## Laboratorio 1 (35 min): índice del corpus y asistente que cita la fuente
**Objetivo:** Usar el índice y el asistente de las diapositivas: buscar, filtrar, preguntar y mirar las fuentes

Se hace en el cuaderno, con ejercicios cortos que van de menos a más. Cada uno tiene su comprobación: dice ✔ o te da una pista.

1. **Ejecuta y mira:** Las tres búsquedas, con la misma pregunta (5 min)
2. **Cambia un valor:** Trae menos trozos (4 min)
3. **Completa los huecos:** Busca solo en el tarifario (5 min)
4. **Completa los huecos:** Pregunta y cuenta las fuentes (5 min)
5. **Escríbelo tú:** Haz tu propia pregunta (7 min)
6. **Escríbelo tú:** Pregunta algo que no está (6 min)
7. **Reto opcional:** Un filtro con dos tipos de documento (8 min)

**Entrega:** Tu cuaderno con las preguntas hechas y sus fuentes, y la carpeta chroma/, con commit local. Es el entregable del bloque 2.

## Laboratorio 2 (25 min): evaluación con RAGAS y una mejora medida
**Objetivo:** Poner nota a la búsqueda y comparar dos buscadores con las mismas preguntas

Se hace en el cuaderno, con ejercicios cortos que van de menos a más. Cada uno tiene su comprobación: dice ✔ o te da una pista.

1. **Ejecuta y mira:** Una cuenta que puedes hacer con los dedos (3 min)
2. **Ejecuta y mira:** La fidelidad de dos respuestas (4 min)
3. **Cambia un valor:** Mira solo el primer trozo (3 min)
4. **Completa los huecos:** Completa la división (4 min)
5. **Completa los huecos:** Pon nota a una pregunta del examen (4 min)
6. **Escríbelo tú:** ¿Mejora la búsqueda híbrida? (5 min)
7. **Reto opcional:** Añade una pregunta al examen (8 min)

**Entrega:** Tu cuaderno con los dos números, antes y después, y una frase que diga qué buscador elegirías, con commit local.

## Para ampliar: los programas completos
No hacen falta para seguir la sesión: son versiones más largas, para quien quiera ver cómo queda todo junto.
Con el `.venv` activado, desde la carpeta de este repositorio:
```
cd practica
python lab_s04_corpus.py
python lab_s05_indice.py
python lab_s05_evaluacion.py
```

Todos los datos del curso son sintéticos.
