"""Sesión 5 · Laboratorio 1: índice, las tres búsquedas y el asistente que cita la fuente, paso a paso.

Cómo ejecutarlo (con el .venv activado, tu .env completo y los trozos de la sesión 4 ya generados):
    python lab_s05_indice.py

Qué hace:
  1. Sube los 21 trozos de la sesión 4 al índice.
  2. Compara las tres búsquedas con tres preguntas.
  3. Busca solo en el tarifario (con filtro).
  4. Responde cinco preguntas del examen y cuenta cuántas citan la fuente.
  5. Pregunta algo que no está en los documentos.
"""
import json

import rag


def titulo(texto):
    print()
    print("=" * 60)
    print(texto)
    print("=" * 60)


titulo("1. Subir los trozos al índice")
print("Trozos en la colección:", rag.indexar())

titulo("2. Las tres búsquedas, con las mismas preguntas")
for pregunta in ["¿Cuánto cuesta el duplicado de tarjeta?", "¿Puedo prepagar mi crédito?",
                 "¿Qué rinde la CTS?"]:
    print(pregunta)
    for modo in ["texto", "vector", "hibrido"]:
        print(f"   {modo:8}", rag.ids_de(rag.buscar(pregunta, modo, top=3)))

titulo("3. Con filtro: solo el tarifario")
solo_tarifario = {"tipo_documento": "tarifario"}
docs = rag.buscar_hibrido("¿Cuánto cuesta el duplicado de tarjeta?", filtro=solo_tarifario)
print(rag.ids_de(docs))

titulo("4. Cinco preguntas del examen, con su fuente")
preguntas = json.load(open(rag.DATOS / "preguntas.json", encoding="utf-8"))
con_fuente = 0
for q in preguntas[:5]:
    texto, fuentes = rag.responder(q["pregunta"])
    if len(fuentes) > 0:
        con_fuente = con_fuente + 1
    print(">", q["pregunta"])
    print(texto)
    print("   fuentes:", fuentes)
print(f"Respuestas que citan la fuente: {con_fuente} de 5")

titulo("5. Una pregunta que no está en los documentos")
texto, fuentes = rag.responder("¿Quién ganó el último mundial de fútbol?")
print(texto)
print("   fuentes:", fuentes, "(vacía: hay que derivar a un asesor)")
