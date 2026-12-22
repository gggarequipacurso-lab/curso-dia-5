"""Sesión 5 · Laboratorio 2: medir el RAG antes y después de una mejora, paso a paso.

Cómo ejecutarlo (con el .venv activado y tu .env completo):
    python lab_s05_evaluacion.py

Qué hace:
  1. Prepara el juez de RAGAS (fidelidad) y el examen (preguntas.json).
  2. Mide la búsqueda híbrida: precisión, exhaustividad y fidelidad.
  3. Mide la misma búsqueda con la reordenación del modelo.
  4. Compara las dos en una tabla y la guarda en evaluacion_s05.csv.

Ojo con el juez: con modelos de razonamiento, el despliegue debe llamarse como el modelo
(por ejemplo gpt-5-mini) para que RAGAS use max_completion_tokens y temperature=1.
"""
import asyncio
import json
import os

import pandas as pd
from openai import AsyncOpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import Faithfulness

import rag


def titulo(texto):
    print()
    print("=" * 60)
    print(texto)
    print("=" * 60)


def precision_recall_at_k(recuperados, relevantes, k):
    aciertos = 0
    for id_trozo in recuperados[:k]:
        if id_trozo in relevantes:
            aciertos = aciertos + 1
    return aciertos / k, aciertos / len(relevantes)


def evaluar(nombre, reordenado):
    """Las tres notas medias de una configuración de búsqueda."""
    suma_p = 0
    suma_r = 0
    for q in preguntas:                                   # 1) la búsqueda, con las 14 preguntas
        ids = rag.ids_de(rag.buscar(q["pregunta"], reordenado=reordenado))
        p, r = precision_recall_at_k(ids, set(q["relevantes"]), 5)
        suma_p = suma_p + p
        suma_r = suma_r + r
    casos = []
    for q in preguntas[:10]:                              # 2) la respuesta, con 10 (cuota)
        docs = rag.buscar(q["pregunta"], reordenado=reordenado)
        contextos = []
        for d in docs:
            contextos.append(d["contenido"])
        casos.append({"user_input": q["pregunta"],
                      "response": rag.generar(q["pregunta"], docs),
                      "retrieved_contexts": contextos})
    notas = asyncio.run(faith.abatch_score(casos))        # el juez puntúa los 10 a la vez
    suma_f = 0
    for nota in notas:
        suma_f = suma_f + nota.value
    return {"configuracion": nombre,
            "precision@5": round(suma_p / len(preguntas), 3),
            "exhaustividad@5": round(suma_r / len(preguntas), 3),
            "fidelidad": round(suma_f / len(notas), 3)}


titulo("1. El juez y el examen")
preguntas = json.load(open(rag.DATOS / "preguntas.json", encoding="utf-8"))
juez = llm_factory(os.environ["LLM_DEPLOYMENT"], client=AsyncOpenAI(), max_tokens=8192)   # margen para razonar
faith = Faithfulness(llm=juez)
print(len(preguntas), "preguntas; trozos en el índice:", rag.indexar())

titulo("2. Búsqueda híbrida (la de base)")
antes = evaluar("híbrida (base)", reordenado=False)
print(antes)

titulo("3. La misma, con reordenación del modelo (una sola mejora)")
despues = evaluar("híbrida + reordenación", reordenado=True)
print(despues)

titulo("4. Antes y después")
tabla = pd.DataFrame([antes, despues])
tabla.to_csv("evaluacion_s05.csv", index=False)
print(tabla.to_string(index=False))
