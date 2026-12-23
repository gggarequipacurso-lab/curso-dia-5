# Chroma en Docker (opcional)

**No hace falta para el curso.** Sin Docker, el índice se guarda en la carpeta `chroma/` de tu portátil y todo funciona igual.
Úsalo si ya tienes Docker y quieres ver Chroma como en una empresa: un servidor aparte al que se conecta tu programa.

## 1 · Arrancar el servidor
En una terminal, dentro de esta carpeta:
```
docker compose up -d
docker compose ps
```
Compruébalo en el navegador: http://localhost:8001/api/v2/heartbeat debe devolver un número.

**¿Docker está dentro de WSL?** Abre la terminal de Ubuntu, entra en esta carpeta (tu disco `C:` está en `/mnt/c`) y ejecuta lo mismo.
Deja esa terminal abierta: si WSL se apaga, el servidor también. Windows llega a él por `localhost`.

## 2 · Decírselo a tu código
Añade dos líneas a tu `.env`:
```
CHROMA_HOST=localhost
CHROMA_PORT=8001
```
Reinicia el kernel y ejecuta el cuaderno desde el principio. Debajo de «Crear la colección» saldrá `Usando el Chroma de Docker`.
Los programas de `practica/` también leen esas dos líneas.

Para volver a la carpeta local, borra las dos líneas y reinicia el kernel. **No cambia nada más del código.**

El índice del servidor empieza vacío: se llena al ejecutar la celda «Subir los fragmentos con su vector» o `python lab_s05_indice.py`.

## 3 · Parar
| Orden | Qué hace |
|---|---|
| `docker compose stop` | Lo para; con `docker compose start` vuelve |
| `docker compose down` | Quita el contenedor y **conserva** los datos |
| `docker compose down -v` | Quita el contenedor y **borra** los datos |

## Si algo falla
| Síntoma | Arreglo |
|---|---|
| `Could not connect to a Chroma server` | El servidor no está arrancado (`docker compose ps`), o WSL se ha apagado |
| `port is already allocated` | Otro programa usa el 8001: cambia el primer número en `docker-compose.yml` (por ejemplo `127.0.0.1:8002:8000`) y pon ese puerto en `CHROMA_PORT` |
| Error de dimensión de los vectores | El índice se creó con otro modelo de embeddings: `docker compose down -v`, vuelve a arrancar e indexa otra vez |

El servidor no tiene contraseña. Solo escucha en tu equipo (`127.0.0.1`): no lo abras a la red.
