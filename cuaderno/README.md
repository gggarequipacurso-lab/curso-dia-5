# `cuaderno/` · La clase

**Es la parte principal del día.** Aquí sigues la explicación y haces los ejercicios.

| | |
|---|---|
| **¿La necesito?** | Sí, todos |
| **¿Qué usa?** | Chroma, guardado en una carpeta de tu portátil. No hace falta Docker |
| **¿Dónde se ejecuta?** | En VS Code, con el kernel **Curso agentes (.venv)** |

## Archivos
| Archivo | Para qué |
|---|---|
| `codigo_sesion05.ipynb` | **Abre este.** El código de clase, qué hace cada línea y los ejercicios con huecos |
| `soluciones_sesion05.ipynb` | Los ejercicios resueltos. Míralo solo después de intentarlo |

## Antes de empezar
1. Tienes el `.env` de la sesión 4 en `C:\cursos\curso-agentes`, con la dirección, la clave y los despliegues.
2. No necesitas haber terminado el día 4: si faltan los trozos y los vectores, el cuaderno los genera.

## Pasos
1. Abre `codigo_sesion05.ipynb`.
2. Arriba a la derecha elige el kernel **Curso agentes (.venv)**.
3. Ejecuta las celdas **en orden**, de arriba abajo, con Mayús+Intro.
4. En cada ejercicio, cambia lo que pide el enunciado y ejecuta la celda de comprobación.

## Qué deberías ver
| En esta celda | Sale |
|---|---|
| La de preparación, al principio | `Entorno listo` |
| «Crear la colección» | `corpus 0` la primera vez y `corpus 21` si ya la habías llenado |
| «Subir los fragmentos con su vector» | `21` |
| Un ejercicio sin hacer | `✘ … todavía no. Pista: …` Es normal: aún tiene huecos |
| Un ejercicio bien hecho | `✔ … correcto` |

Los textos del modelo cambian de una persona a otra. Eso está bien.

## Qué archivos se crean aquí
`trozos_300.json`, `emb_300.npy` y la carpeta `chroma/`, que es el índice. Puedes borrarlos: el cuaderno los vuelve a crear.

## Si algo falla
| Síntoma | Arreglo |
|---|---|
| `NameError: name '…' is not defined` | Falta ejecutar una celda anterior. Reinicia el kernel y ejecuta desde el principio |
| `Faltan en el .env: […]` | Añade esas variables a tu `.env` y vuelve a ejecutar la celda de preparación |
| Error de dimensión de los vectores | Cambiaste de modelo de embeddings. Reinicia el kernel, borra `chroma/`, `trozos_300.json` y `emb_300.npy`, y ejecuta desde el principio |
| Chroma no se puede instalar | Usa la carpeta `version_sin_chroma/`: es la misma clase |
