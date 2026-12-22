"""Sesión 4 · Laboratorio 2: trocear y vectorizar los documentos de la Caja, paso a paso.

Es el laboratorio 2 hecho de principio a fin, para leerlo con calma.
Cada paso imprime un título, así se ve en la terminal qué parte se está ejecutando.

Cómo ejecutarlo (con el .venv activado y tu .env completo):
    python lab_s04_corpus.py

Qué hace:
  1. Prepara el cortador de textos y el modelo de embeddings.
  2. Corta los cuatro documentos: primero por secciones, después en trozos de 300.
  3. Compara con trozos grandes de 1000, que mezclan temas.
  4. Convierte los trozos en vectores.
  5. Guarda datos/trozos_300.json y datos/emb_300.npy, que usa la sesión 5.
  6. Prueba cinco preguntas: qué tres trozos se parecen más a cada una.

La regla de troceo es la del curso (la esperan la sesión 5 y preguntas.json):
los ids son <prefijo>-<número>, numerados desde 1 dentro de cada documento.
"""
import json
import os
from pathlib import Path

import numpy as np
from dotenv import find_dotenv, load_dotenv
from langchain.embeddings import init_embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv(find_dotenv(usecwd=True), override=True)
DATOS = Path(__file__).resolve().parents[1] / "datos"     # la carpeta datos/ del curso

# Para cada archivo: cómo empieza el id de sus trozos y qué tipo de documento es.
PREFIJOS = {"faq.md": "faq", "politica_creditos.md": "politica",
            "productos_ahorro.md": "ahorro", "tarifario.md": "tarifario"}
TIPOS = {"faq.md": "faq", "politica_creditos.md": "politica_credito",
         "productos_ahorro.md": "producto_ahorro", "tarifario.md": "tarifario"}


def titulo(texto):
    """Imprime el título de cada paso, para ver por dónde va el programa."""
    print()
    print("=" * 60)
    print(texto)
    print("=" * 60)


def cortar_secciones(texto):
    """Paso 1 del troceo: una sección por cada «## »; el título va con la primera."""
    partes = texto.split("\n## ")          # corta antes de cada "## "
    secciones = []
    for parte in partes[1:]:               # la parte 0 es el título del documento
        secciones.append("## " + parte)    # le devolvemos su "## "
    secciones[0] = partes[0] + "\n" + secciones[0]
    return secciones


def nombre_de(seccion):
    """El nombre de una sección: lo que va detrás de «## »."""
    for linea in seccion.split("\n"):
        if linea.startswith("## "):
            return linea[3:]


def trocear(cortador):
    """Corta los cuatro documentos y devuelve la lista de trozos con sus etiquetas."""
    corpus = []
    for archivo in PREFIJOS:                               # los cuatro documentos
        texto = (DATOS / "corpus" / archivo).read_text(encoding="utf-8")
        numero = 0                                         # se numera por documento
        for seccion in cortar_secciones(texto):            # paso 1: secciones
            nombre = nombre_de(seccion)
            for contenido in cortador.split_text(seccion):     # paso 2: tamaño
                numero = numero + 1
                corpus.append({
                    "id": PREFIJOS[archivo] + "-" + str(numero),
                    "contenido": contenido,
                    "fuente": archivo,
                    "seccion": nombre,
                    "cita": archivo + " §" + nombre.replace(". ", " ", 1),
                    "tipo_documento": TIPOS[archivo],
                })
    return corpus


# ----------------------------------------------------------------------
titulo("1. Preparar el cortador y el modelo de embeddings")
cortador = RecursiveCharacterTextSplitter(
    chunk_size=300,                                   # como mucho 300 caracteres
    chunk_overlap=50,                                 # 50 de solape entre vecinos
    separators=["\n## ", "\n\n", "\n", ". ", " "],    # dónde prefiere cortar
)
emb = init_embeddings(os.environ["EMBEDDINGS_MODEL"])
print("Embeddings:", os.environ["EMBEDDINGS_MODEL"])

# ----------------------------------------------------------------------
titulo("2. Trocear los cuatro documentos (300 con 50 de solape)")
trozos = trocear(cortador)
print(len(trozos), "trozos")
for t in trozos:
    print(f"  {t['id']:12} {len(t['contenido']):4} caracteres   {t['cita']}")

# ----------------------------------------------------------------------
titulo("3. Para comparar: trozos de 1000 sin mirar las secciones")
grande = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
cuantos = 0
for archivo in PREFIJOS:
    texto = (DATOS / "corpus" / archivo).read_text(encoding="utf-8")
    cuantos = cuantos + len(grande.split_text(texto))
print(cuantos, "trozos grandes: cada uno mezcla varias secciones")

# ----------------------------------------------------------------------
titulo("4. Convertir los trozos en vectores")
textos = []
for t in trozos:
    textos.append(t["contenido"])
vectores = np.array(emb.embed_documents(textos))      # una sola llamada para todos
print("Tabla de vectores:", vectores.shape, "(trozos, números por trozo)")

# ----------------------------------------------------------------------
titulo("5. Guardar los dos archivos para la sesión 5")
texto_json = json.dumps(trozos, ensure_ascii=False, indent=1)
(DATOS / "trozos_300.json").write_text(texto_json, encoding="utf-8")
np.save(DATOS / "emb_300.npy", vectores)
print("Guardados en", DATOS, ": trozos_300.json y emb_300.npy")

# ----------------------------------------------------------------------
titulo("6. Probar la búsqueda con cinco preguntas")
PREGUNTAS = ["¿Cuánto cuesta el duplicado de tarjeta?",
             "¿Puedo adelantar pagos sin penalidad?",
             "¿Qué interés da la cuenta CTS?",
             "¿Dónde presento un reclamo?",
             "¿Quién aprueba un crédito de S/ 35,000?"]
for pregunta in PREGUNTAS:
    v_pregunta = np.array(emb.embed_query(pregunta))
    parecidos = vectores @ v_pregunta                  # un número por trozo
    orden = np.argsort(parecidos)[::-1]                # del más parecido al menos
    mejores = []
    for posicion in orden[:3]:
        mejores.append(trozos[posicion]["id"])
    print(f"  {pregunta:42} -> {mejores}")
