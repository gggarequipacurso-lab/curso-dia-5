"""Sesión 5 · El asistente RAG completo, en un solo archivo y con las funciones del cuaderno.

Lo usan lab_s05_indice.py y lab_s05_evaluacion.py con «import rag».
Todo corre en tu portátil: el índice vive en una carpeta local y lo único externo
es la API del modelo (chat y embeddings), configurada en el .env.

Partes:
  1. Configuración: cliente, despliegues y carpeta de datos.
  2. La colección (el índice vectorial).
  3. Subir los trozos de la sesión 4.
  4. Las tres búsquedas: por significado, por palabras (BM25) e híbrida (RRF).
  5. Reordenar con el propio modelo (opcional).
  6. Generar la respuesta citando la fuente.
"""
import json
import math
import os
import re
from collections import Counter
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

por_id = {}          # id -> trozo completo (texto y etiquetas); lo llena indexar()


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
        por_id[t["id"]] = t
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


# ---------------------------------------------------------------- 4a. Por significado
def buscar_vector(pregunta, top=5, filtro=None):
    """Los trozos más parecidos por significado, como fichas (etiquetas, id, texto y similitud)."""
    r = col.query(query_embeddings=[embed(pregunta)], n_results=top, where=filtro)
    resultados = []
    for i in range(len(r["ids"][0])):
        ficha = dict(r["metadatas"][0][i])
        ficha["id"] = r["ids"][0][i]
        ficha["contenido"] = r["documents"][0][i]
        ficha["similitud"] = round(1 - r["distances"][0][i], 3)
        resultados.append(ficha)
    return resultados


# ---------------------------------------------------------------- 4b. Por palabras (BM25)
def palabras(texto):
    return re.findall(r"\w+", texto.lower())


def rareza(palabra, textos):
    """Cuanto más rara es la palabra entre los textos, más pesa (idf)."""
    n = 0
    for texto in textos:
        if palabra in palabras(texto):
            n = n + 1
    N = len(textos)
    return math.log(1 + (N - n + 0.5) / (n + 0.5))


def puntos_bm25(pregunta, texto, textos):
    """Rareza × repetición (con freno) de cada palabra de la pregunta que está en el texto."""
    largos = []
    for t in textos:
        largos.append(len(palabras(t)))
    media = sum(largos) / len(largos)
    largo = len(palabras(texto))
    cuenta = Counter(palabras(texto))
    total = 0
    for p in set(palabras(pregunta)):
        veces = cuenta[p]
        if veces > 0:
            ajuste = 0.25 + 0.75 * largo / media      # b = 0.75
            freno = veces * 2.5 / (veces + 1.5 * ajuste)   # k1 = 1.5
            total = total + rareza(p, textos) * freno
    return total


def buscar_texto(pregunta, top=5, filtro=None):
    """Los ids de los trozos con más puntos BM25, del mejor al peor."""
    todo = col.get(where=filtro)
    textos_f = todo["documents"]
    puntuados = []
    for i in range(len(textos_f)):
        puntos = puntos_bm25(pregunta, textos_f[i], textos_f)
        if puntos > 0:
            puntuados.append((puntos, todo["ids"][i]))
    puntuados.sort(reverse=True)
    ids = []
    for puntos, id_trozo in puntuados[:top]:
        ids.append(id_trozo)
    return ids


# ---------------------------------------------------------------- 4c. Híbrida (RRF)
def fusionar(listas):
    """Reciprocal Rank Fusion: cada lista suma 1 / (60 + puesto) a cada id."""
    puntos = {}
    for lista in listas:
        for puesto, id_trozo in enumerate(lista, start=1):
            antes = puntos.get(id_trozo, 0)
            puntos[id_trozo] = antes + 1 / (60 + puesto)
    ordenados = []
    for id_trozo in puntos:
        ordenados.append((puntos[id_trozo], id_trozo))
    ordenados.sort(reverse=True)
    return ordenados


def buscar_hibrido(pregunta, top=5, filtro=None):
    """Significado + palabras, fusionadas con RRF. Devuelve fichas completas."""
    if not por_id:                      # si no se ha indexado en esta ejecución
        indexar()
    por_significado = ids_de(buscar_vector(pregunta, 30, filtro))
    por_palabras = buscar_texto(pregunta, 30, filtro)
    ordenados = fusionar([por_significado, por_palabras])
    resultados = []
    for puntos, id_trozo in ordenados[:top]:
        ficha = dict(por_id[id_trozo])
        ficha["rrf"] = round(puntos, 4)
        resultados.append(ficha)
    return resultados


# ---------------------------------------------------------------- 5. Reordenar con el modelo
REGLA = "Puntúa de 0 a 3 cuánto ayuda el fragmento a responder la pregunta. Responde solo el número."


def nota_del_llm(pregunta, fragmento):
    entrada = "Pregunta: " + pregunta + "\nTrozo: " + fragmento
    r = client.responses.create(model=LLM, instructions=REGLA, input=entrada)
    for caracter in r.output_text:
        if caracter in "0123":
            return int(caracter)
    return 0


def reordenar(pregunta, docs, top=3):
    """El modelo pone nota a cada candidato; primero los de 3, luego los de 2..."""
    for d in docs:
        d["relevancia"] = nota_del_llm(pregunta, d["contenido"])
    ordenados = []
    for nota in [3, 2, 1, 0]:
        for d in docs:
            if d["relevancia"] == nota:
                ordenados.append(d)
    return ordenados[:top]


def buscar(pregunta, modo="hibrido", top=5, filtro=None, reordenado=False):
    """Una sola puerta para las tres búsquedas. Devuelve siempre fichas."""
    if not por_id:
        indexar()
    cuantos = 2 * top if reordenado else top       # al reordenar, el doble de candidatos
    if modo == "texto":
        docs = []
        for id_trozo in buscar_texto(pregunta, cuantos, filtro):
            docs.append(por_id[id_trozo])
    elif modo == "vector":
        docs = buscar_vector(pregunta, cuantos, filtro)
    else:
        docs = buscar_hibrido(pregunta, cuantos, filtro)
    if reordenado:
        return reordenar(pregunta, docs, top)
    return docs


# ---------------------------------------------------------------- 6. Responder citando la fuente
INSTRUCCIONES = ("Responde SOLO con el contexto. Después de cada dato, pon su fuente entre "
                 "corchetes, tal como aparece en el contexto, por ejemplo "
                 "[tarifario.md §Tarjeta de débito]. Si no está en el contexto, di que no lo sabes.")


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
    docs = buscar_hibrido(pregunta, top)
    texto = generar(pregunta, docs)
    fuentes = []
    for d in docs:
        if "[" + d["cita"] + "]" in texto and d["cita"] not in fuentes:
            fuentes.append(d["cita"])
    return texto, fuentes
