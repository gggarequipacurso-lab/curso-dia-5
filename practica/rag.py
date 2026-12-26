"""Sesión 5 · El asistente RAG completo, en un solo archivo y con las funciones del cuaderno.

Lo usan lab_s05_indice.py y lab_s05_evaluacion.py con «import rag».
Todo corre en tu portátil: el índice vive en una carpeta local y lo único externo
es la API del modelo (chat y embeddings), configurada en el .env.

Partes:
  1. Configuración: cliente, despliegues y carpeta de datos.
  2. La colección (el índice vectorial).
  3. Subir los trozos de la sesión 4.
  4. Buscar por significado, con filtro opcional.
  5. Generar la respuesta citando la fuente.
"""
import json
import os
from pathlib import Path

import numpy as np
from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

# ---------------------------------------------------------------- 1. Configuración
load_dotenv(find_dotenv(usecwd=True), override=True)
DATOS = Path(__file__).resolve().parents[1] / "datos"     # la carpeta datos/ del curso
client = OpenAI()                                         # OPENAI_BASE_URL y OPENAI_API_KEY del .env
EMB = os.environ["EMBEDDINGS_DEPLOYMENT"]                 # despliegue de embeddings, a secas
LLM = os.environ["LLM_DEPLOYMENT"]                        # despliegue de chat, a secas

# ---------------------------------------------------------------- 2. La colección (Chroma)
import chromadb  # noqa: E402

if os.getenv("CHROMA_HOST"):      # opcional: Chroma en Docker (carpeta chroma_docker/)
    chroma = chromadb.HttpClient(host=os.environ["CHROMA_HOST"], port=int(os.getenv("CHROMA_PORT", "8001")))
else:                             # lo normal: el índice en una carpeta de tu portátil
    chroma = chromadb.PersistentClient(path=os.getenv("CHROMA_DIR", "./chroma"))
col = chroma.get_or_create_collection(
    "corpus", configuration={"hnsw": {"space": "cosine"}}, embedding_function=None)
# ---------------------------------------------------------------- fin de la parte 2


# ---------------------------------------------------------------- 3. Subir los trozos
def indexar():
    """Sube los trozos de la sesión 4 con sus vectores guardados (no vuelve a vectorizar)."""
    trozos = json.loads((DATOS / "trozos_300.json").read_text(encoding="utf-8"))
    vectores = np.load(DATOS / "emb_300.npy")
    for i in range(len(trozos)):
        t = trozos[i]
        etiquetas = {"fuente": t["fuente"], "seccion": t["seccion"],
                     "cita": t["cita"], "tipo_documento": t["tipo_documento"]}
        col.upsert(ids=[t["id"]], documents=[t["contenido"]],
                   embeddings=[vectores[i].tolist()], metadatas=[etiquetas])
    return col.count()


def embed(texto):
    """El vector de un texto, con el mismo despliegue que vectorizó los trozos."""
    r = client.embeddings.create(model=EMB, input=texto)
    return r.data[0].embedding


def ids_de(docs):
    """De una lista de fichas, solo sus ids."""
    ids = []
    for d in docs:
        ids.append(d["id"])
    return ids


# ---------------------------------------------------------------- 4. Buscar por significado
def buscar_vector(pregunta, top=5, filtro=None):
    """Los trozos más parecidos por significado, como fichas (etiquetas, id, texto y similitud)."""
    if col.count() == 0:                # si el índice está vacío, se llena
        indexar()
    r = col.query(query_embeddings=[embed(pregunta)], n_results=top, where=filtro)
    resultados = []
    for i in range(len(r["ids"][0])):
        ficha = dict(r["metadatas"][0][i])
        ficha["id"] = r["ids"][0][i]
        ficha["contenido"] = r["documents"][0][i]
        ficha["similitud"] = round(1 - r["distances"][0][i], 3)
        resultados.append(ficha)
    return resultados


# ---------------------------------------------------------------- 5. Responder citando la fuente
INSTRUCCIONES = ("Responde SOLO con el contexto. Después de cada dato, pon su fuente entre "
                 "corchetes, tal como aparece en el contexto, por ejemplo "
                 "[tarifario.md §Tarjeta de débito]. Comprueba que el contexto habla del mismo "
                 "producto que la pregunta: una tarjeta de crédito no es un crédito. Si la "
                 "respuesta no está en el contexto, contesta solo «No lo sé», sin citar nada.")


def generar(pregunta, docs):
    """La respuesta, con cada trozo del contexto precedido de su cita."""
    contexto = ""
    for d in docs:
        contexto = contexto + "[" + d["cita"] + "] " + d["contenido"] + "\n\n"
    r = client.responses.create(model=LLM, instructions=INSTRUCCIONES,
                                input="Contexto:\n" + contexto + "Pregunta: " + pregunta)
    return r.output_text


def responder(pregunta, top=5):
    """Busca, responde y devuelve (texto, fuentes que la respuesta cita de verdad)."""
    docs = buscar_vector(pregunta, top)
    texto = generar(pregunta, docs)
    fuentes = []
    for d in docs:
        if "[" + d["cita"] + "]" in texto and d["cita"] not in fuentes:
            fuentes.append(d["cita"])
    return texto, fuentes
