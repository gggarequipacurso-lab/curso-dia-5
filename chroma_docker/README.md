# `chroma_docker/` · Chroma como servidor, con Docker

**Opcional.** Cambia el lugar donde se guarda el índice: en vez de una carpeta de tu portátil, un servidor aparte, como en una empresa.

| | |
|---|---|
| **¿La necesito?** | No. Solo si ya tienes Docker y quieres probarlo |
| **¿Qué cambia?** | Dos líneas de tu `.env`. El cuaderno y los programas son los mismos |
| **¿Qué necesito?** | Docker funcionando, y el paquete `chromadb` del día 5 instalado en tu `.venv` |

## Archivos
| Archivo | Para qué |
|---|---|
| `docker-compose.yml` | La receta del servidor: versión 1.5.9 de Chroma, puerto 8001 y dónde se guardan los datos |

## Pasos
**1 · Arranca el servidor.** En una terminal, dentro de esta carpeta:
```
docker compose up -d
```
> **¿Tu Docker está dentro de WSL?** Usa la terminal de Ubuntu. Tu disco `C:` está en `/mnt/c`. **Deja esa terminal abierta**: si WSL se apaga, el servidor también.

**2 · Comprueba que responde.** Abre en el navegador http://localhost:8001/api/v2/heartbeat. Debe salir un número.

**3 · Añade estas dos líneas a tu `.env`:**
```
CHROMA_HOST=localhost
CHROMA_PORT=8001
```

**4 · Reinicia el kernel** y ejecuta `cuaderno/codigo_sesion05.ipynb` desde el principio. Los programas de `practica/` también leen esas líneas.

## Qué deberías ver
Debajo de «Crear la colección», en el cuaderno:

| Sale | Quiere decir |
|---|---|
| `Usando el Chroma de Docker: corpus 0` | Correcto: usas el servidor. Empieza vacío y se llena en la celda siguiente |
| `Usando el índice de tu carpeta ./chroma` | No ha leído las dos líneas: revisa el `.env` y reinicia el kernel |

## Volver a la carpeta local
Borra las dos líneas del `.env` y reinicia el kernel.

## Parar el servidor
| Orden | Qué hace con tus datos |
|---|---|
| `docker compose stop` | Los conserva. Vuelve con `docker compose start` |
| `docker compose down` | Los conserva. Vuelve con `docker compose up -d` |
| `docker compose down -v` | **Los borra** |

## Si algo falla
| Síntoma | Arreglo |
|---|---|
| `Could not connect to a Chroma server` | El servidor está parado. Mira `docker compose ps` y arráncalo. Si usas WSL, abre su terminal |
| `port is already allocated` | Otro programa usa el 8001. En `docker-compose.yml` pon `127.0.0.1:8002:8000` y en el `.env`, `CHROMA_PORT=8002` |
| Error de dimensión de los vectores | Cambiaste de modelo de embeddings. `docker compose down -v`, `docker compose up -d`, borra `trozos_300.json` y `emb_300.npy`, y ejecuta desde el principio |

El servidor no tiene contraseña y solo escucha en tu equipo. No lo abras a la red.
