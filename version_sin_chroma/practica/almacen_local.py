"""Almacén vectorial local, en Python puro: sustituye a Chroma en la versión sin Chroma del día 5.

No necesita instalar nada: solo usa json, math y pathlib, que vienen con Python.
Tiene los mismos métodos que usa el curso de una colección de Chroma, con los mismos nombres
y la misma forma de respuesta, para que el resto del código no cambie:

    col = Coleccion("indice_local.json")      # se guarda en ese archivo
    col = Coleccion()                         # solo en memoria (sin archivo)
    col.upsert(ids=[...], documents=[...], embeddings=[...], metadatas=[...])
    col.count()
    col.get(ids=None, where=None)             -> {"ids": [...], "documents": [...], "metadatas": [...]}
    col.query(query_embeddings=[v], n_results=5, where=None)
                                              -> {"ids": [[...]], "documents": [[...]],
                                                  "metadatas": [[...]], "distances": [[...]]}
    col.delete(where={...})

Filtros (where) que entiende: {"campo": valor} y {"campo": {"$in": [valor1, valor2]}}.
Busca comparando la pregunta con TODOS los trozos: perfecto para cientos o pocos miles;
para millones se usa una base vectorial de verdad (Chroma, Azure AI Search...).
"""
import json
import math
from pathlib import Path


def coseno(a, b):
    """Similitud coseno entre dos vectores: 1 = misma dirección, 0 = nada que ver."""
    producto = 0.0
    largo_a = 0.0
    largo_b = 0.0
    for x, y in zip(a, b):
        producto = producto + x * y
        largo_a = largo_a + x * x
        largo_b = largo_b + y * y
    if largo_a == 0 or largo_b == 0:
        return 0.0
    return producto / (math.sqrt(largo_a) * math.sqrt(largo_b))


def cumple(etiquetas, where):
    """True si las etiquetas de un trozo cumplen el filtro (o si no hay filtro)."""
    if not where:
        return True
    for campo, valor in where.items():
        if isinstance(valor, dict):                    # {"$in": [...]}
            if etiquetas.get(campo) not in valor["$in"]:
                return False
        elif etiquetas.get(campo) != valor:            # igualdad
            return False
    return True


class Coleccion:
    """Una colección de trozos: id -> texto, vector y etiquetas."""

    def __init__(self, archivo=None):
        self.archivo = archivo                         # None: solo en memoria
        self.filas = {}
        if archivo and Path(archivo).exists():         # si ya existía, la carga
            self.filas = json.loads(Path(archivo).read_text(encoding="utf-8"))

    def guardar(self):
        if self.archivo:
            Path(self.archivo).write_text(json.dumps(self.filas, ensure_ascii=False),
                                          encoding="utf-8")

    def upsert(self, ids, documents, embeddings, metadatas=None):
        """Inserta los nuevos y actualiza los que ya existen con el mismo id."""
        for i in range(len(ids)):
            etiquetas = metadatas[i] if metadatas else {}
            self.filas[ids[i]] = {"documento": documents[i],
                                  "vector": [float(x) for x in embeddings[i]],
                                  "etiquetas": dict(etiquetas)}
        self.guardar()

    def count(self):
        return len(self.filas)

    def get(self, ids=None, where=None, include=None):
        """Los trozos que cumplen el filtro (y, si se pasan ids, solo esos)."""
        r = {"ids": [], "documents": [], "metadatas": []}
        for id_trozo, fila in self.filas.items():
            if ids is not None and id_trozo not in ids:
                continue
            if cumple(fila["etiquetas"], where):
                r["ids"].append(id_trozo)
                r["documents"].append(fila["documento"])
                r["metadatas"].append(fila["etiquetas"])
        return r

    def delete(self, ids=None, where=None):
        """Borra por ids o por filtro."""
        for id_trozo in self.get(ids=ids, where=where)["ids"]:
            del self.filas[id_trozo]
        self.guardar()

    def query(self, query_embeddings, n_results=10, where=None, include=None):
        """Los n_results trozos más cercanos a cada vector de pregunta (distancia = 1 - coseno)."""
        r = {"ids": [], "documents": [], "metadatas": [], "distances": []}
        for pregunta in query_embeddings:
            puntuados = []
            for id_trozo, fila in self.filas.items():
                if cumple(fila["etiquetas"], where):
                    distancia = 1 - coseno(pregunta, fila["vector"])
                    puntuados.append((distancia, id_trozo))
            puntuados.sort()                           # de menor a mayor distancia
            ids, documentos, etiquetas, distancias = [], [], [], []
            for distancia, id_trozo in puntuados[:n_results]:   # los más cercanos
                ids.append(id_trozo)
                documentos.append(self.filas[id_trozo]["documento"])
                etiquetas.append(self.filas[id_trozo]["etiquetas"])
                distancias.append(distancia)
            r["ids"].append(ids)                       # una lista por pregunta
            r["documents"].append(documentos)
            r["metadatas"].append(etiquetas)
            r["distances"].append(distancias)
        return r
