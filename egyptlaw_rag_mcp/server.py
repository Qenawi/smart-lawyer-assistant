# -*- coding: utf-8 -*-
"""
Egyptian Law RAG MCP Server (Fixed & Stable)
Python 3.10+
"""

import asyncio
import websockets
import json
import sqlite3
import pickle
import numpy as np
import urllib.request
import subprocess
import datetime
import threading
import time
import os

# ---------------------------------------------------------
# DB INIT
# ---------------------------------------------------------
DB_PATH = "db/egyptlaw.db"

def init_case_log_table():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS caselog (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            answer TEXT,
            ts TEXT
        )
    """)
    conn.commit()
    conn.close()

init_case_log_table()

# ---------------------------------------------------------
# MODEL PICKER
# ---------------------------------------------------------

def pick_best_model():
    try:
        out = subprocess.check_output(["ollama", "list"]).decode("utf-8").splitlines()
    except:
        return "qwen2:7b"

    preferred = [
        "qwen3:14b",
        "qwen2:14b",
        "qwen:14b",
        "qwen2.5:7b",
        "qwen2:7b",
        "qwen:7b",
        "mistral:7b",
        "llama3",
        "llama2",
        "phi3"
    ]

    for p in preferred:
        for m in out:
            if p in m:
                return p.split(" ")[0]

    return "qwen2:7b"

LLM_MODEL = pick_best_model()
print("[MCP SERVER] Using language model:", LLM_MODEL)

# ---------------------------------------------------------
# EMBEDDINGS
# ---------------------------------------------------------
def embed(text):
    url = "http://localhost:11434/api/embeddings"
    payload = {"model": "nomic-embed-text", "prompt": text}
    data = json.dumps(payload).encode()

    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    resp = urllib.request.urlopen(req)
    body = json.loads(resp.read().decode())

    return body["embedding"]

# ---------------------------------------------------------
# COSINE
# ---------------------------------------------------------
def cosine(a, b):
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

# ---------------------------------------------------------
# RAG SEARCH
# ---------------------------------------------------------
def rag_search(question):
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT chunk, embedding FROM law").fetchall()

    q_emb = embed(question)

    scored = []
    for chunk, emb in rows:
        emb_vec = pickle.loads(emb)
        score = cosine(q_emb, emb_vec)
        scored.append((score, chunk))

    scored = sorted(scored, reverse=True)[:5]  # Increased from 2 to 5 for better coverage

    return scored

# ---------------------------------------------------------
# LLM ANSWER (SIMPLE, SYNC, NO THREAD JOIN)
# ---------------------------------------------------------
def llm_answer(context, question, timeout_sec=450):
    if len(context) > 1500:
        context = context[:1500]

    prompt = f"""
أنت محام متخصص في القانون المصري.
استخدم النصوص القانونية التالية فقط للإجابة:

{context}

قدّم إجابة قانونية دقيقة تشمل:
- التعريف القانوني
- المادة أو النص القانوني (إن وجد)
- التحليل القانوني
- الاستثناءات
- العقوبة أو الحكم
- الخلاصة

السؤال:
{question}
"""

    try:
        out = subprocess.check_output(
            ["ollama", "run", LLM_MODEL],
            input=prompt.encode("utf-8"),
            stderr=subprocess.STDOUT,
            timeout=timeout_sec
        )
        return out.decode("utf-8", errors="ignore")

    except subprocess.TimeoutExpired:
        return f"[ERROR] معالجة النص من النموذج استغرقت وقتًا أطول من ({timeout_sec}s)."

    except subprocess.CalledProcessError as e:
        return f"[ERROR] خطأ في النموذج:\n{e.output.decode('utf-8', errors='ignore')}"

    except Exception as e:
        return f"[ERROR] خطأ غير متوقع: {str(e)}"

# ---------------------------------------------------------
# RAG → LAW PIPELINE (SYNC)
# ---------------------------------------------------------
def answer_with_law(question):
    print("[RAG] User question:", question)

    try:
        rag_results = rag_search(question)
    except Exception as e:
        return f"[ERROR] RAG search failed: {str(e)}"

    if not rag_results:
        return "لم يتم العثور على أي نص قانوني متعلق بالسؤال."

    context = "\n\n".join([chunk for score, chunk in rag_results])

    return llm_answer(context, question)

# ---------------------------------------------------------
# LOGGING TOOL
# ---------------------------------------------------------
def log_case(question, answer):
    try:
        ts = datetime.datetime.now().isoformat()
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO caselog (question, answer, ts) VALUES (?, ?, ?)",
            (question, answer, ts)
        )
        conn.commit()
        conn.close()
        return "OK"
    except Exception as e:
        return f"LOG ERROR: {str(e)}"

# ---------------------------------------------------------
# MCP JSON-RPC HANDLER (FULLY FIXED)
# ---------------------------------------------------------
# ---------------------------------------------------------
# FULL FIXED MCP JSON-RPC HANDLER (COPY–PASTE THIS)
# ---------------------------------------------------------
async def handle_mcp(websocket):
    print("[MCP] Client connected")

    try:
        async for raw_msg in websocket:

            # ---------------------------------------------
            # 1) Parse JSON safely
            # ---------------------------------------------
            try:
                msg = json.loads(raw_msg)
            except Exception as e:
                await websocket.send(json.dumps({
                    "error": {"message": f"JSON parse error: {str(e)}"}
                }))
                continue

            msg_id = msg.get("id")
            method = msg.get("method")
            params = msg.get("params", {})

            # Helper: JSON-RPC result wrapper
            async def send_result(result):
                await websocket.send(json.dumps({
                    "id": msg_id,
                    "result": result
                }))

            # ---------------------------------------------------------
            # 2) MCP "initialize" handshake (MUST BE FIRST)
            # ---------------------------------------------------------
            if method == "initialize":
                await send_result({
                    "protocolVersion": "2024-02-01",
                    "serverInfo": {
                        "name": "egypt_law_rag_server",
                        "version": "1.0"
                    },
                    "capabilities": {
                        "tools": {
                            "tools.answer_with_law": {
                                "description": "Answer Egyptian law questions using RAG"
                            },
                            "tools.log_case": {
                                "description": "Store question/answer pair in case log"
                            }
                        }
                    }
                })
                continue

            # ---------------------------------------------------------
            # 3) No method → error
            # ---------------------------------------------------------
            if not method:
                await send_result({"error": "No method provided"})
                continue

            # ---------------------------------------------------------
            # 4) Router
            # ---------------------------------------------------------
            try:

                # =====================================================
                # tools.answer_with_law
                # (OFFLOADED TO A THREAD)
                # =====================================================
                if method == "tools.answer_with_law":
                    q = params.get("question", "")
                    print(f"[MCP] RAG request: {q}")

                    try:
                        # run heavy RAG+LLM pipeline off the event-loop
                        answer = await asyncio.to_thread(answer_with_law, q)
                        await send_result({"answer": answer})

                    except Exception as e2:
                        err_msg = f"MCP SERVER ERROR: {str(e2)}"
                        print("[MCP] Tool error:", err_msg)
                        await send_result({"error": err_msg})

                    continue

                # =====================================================
                # tools.log_case
                # =====================================================
                if method == "tools.log_case":
                    q = params.get("question", "")
                    a = params.get("answer", "")

                    print(f"[MCP] Log case: {q}")

                    try:
                        status = await asyncio.to_thread(log_case, q, a)
                        await send_result({"status": status})
                    except Exception as e2:
                        err = f"MCP LOG ERROR: {str(e2)}"
                        print("[MCP] Log error:", err)
                        await send_result({"error": err})

                    continue

                # =====================================================
                # ping
                # =====================================================
                if method == "ping":
                    await send_result({"pong": True})
                    continue

                # =====================================================
                # Unknown method
                # =====================================================
                await send_result({"error": f"Unknown method: {method}"})


            # ---------------------------------------------------------
            # Tool-level error (should not crash websocket)
            # ---------------------------------------------------------
            except Exception as tool_error:
                err_msg = f"MCP INTERNAL ERROR: {repr(tool_error)}"
                print("[MCP] INTERNAL ERROR:", err_msg)
                await send_result({"error": err_msg})

    # ---------------------------------------------------------
    # Normal disconnect
    # ---------------------------------------------------------
    except websockets.exceptions.ConnectionClosed:
        print("[MCP] Client disconnected")

    # ---------------------------------------------------------
    # Fatal socket error
    # ---------------------------------------------------------
    except Exception as e:
        print("[MCP] Connection handler crashed:", str(e))


# ---------------------------------------------------------
# SERVER START
# ---------------------------------------------------------
async def main():
    print("[MCP SERVER] Starting on ws://localhost:8765 ...")

    async with websockets.serve(
        handle_mcp,
        "localhost",
        8765,
        ping_interval=30,
        ping_timeout=30,
        max_size=10_000_000
    ):
        await asyncio.Future()

asyncio.run(main())
