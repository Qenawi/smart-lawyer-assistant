#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MrLawyer v1.0 - Egyptian Law AI CLI
All-in-One: RAG + LLM (No MCP Server Required)
"""

import sys
import sqlite3
import pickle
import json
import urllib.request
import subprocess
import numpy as np
import os
from pathlib import Path

# ---------------------------------------------------------
# TERMINAL COLORS
# ---------------------------------------------------------
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# ---------------------------------------------------------
# LOAD CONFIG FROM .env
# ---------------------------------------------------------
def load_env():
    """Load configuration from .env file"""
    env_path = Path(__file__).parent / ".env"
    config = {
        "DB_PATH": "egyptlaw_rag_mcp/db/egyptlaw.db",
        "OLLAMA_MODEL": "qwen3:14b",
        "OLLAMA_EMBED_MODEL": "nomic-embed-text",
        "RAG_TOP_K": "5",
        "LLM_TIMEOUT": "180"
    }

    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    config[key.strip()] = value.strip()

    return config

CONFIG = load_env()
DB_PATH = CONFIG["DB_PATH"]
OLLAMA_MODEL = CONFIG["OLLAMA_MODEL"]
OLLAMA_EMBED_MODEL = CONFIG["OLLAMA_EMBED_MODEL"]
RAG_TOP_K = int(CONFIG["RAG_TOP_K"])
LLM_TIMEOUT = int(CONFIG["LLM_TIMEOUT"])

# ---------------------------------------------------------
# ANIMATIONS
# ---------------------------------------------------------
def animate_with_message(message, stop_event):
    """Animate a loading spinner with a message"""
    import time
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    idx = 0
    while not stop_event.is_set():
        print(f"\r{Colors.OKCYAN}{frames[idx % len(frames)]} {message}...{Colors.ENDC}", end="", file=sys.stderr)
        sys.stderr.flush()
        idx += 1
        stop_event.wait(0.08)
    print(f"\r{' ' * (len(message) + 10)}\r", end="", file=sys.stderr)
    sys.stderr.flush()

# ---------------------------------------------------------
# EMBEDDINGS
# ---------------------------------------------------------
def embed(text, retries=3, delay=2):
    """Generate embedding using Ollama"""
    import time
    url = "http://localhost:11434/api/embeddings"
    payload = {"model": OLLAMA_EMBED_MODEL, "prompt": text}
    data = json.dumps(payload).encode()

    for attempt in range(1, retries+1):
        try:
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
            resp = urllib.request.urlopen(req, timeout=20)
            body = json.loads(resp.read().decode())
            if "embedding" in body:
                return body["embedding"]
            raise ValueError("Missing 'embedding' key")
        except Exception as e:
            print(f"[WARN] Embedding failed (attempt {attempt}/{retries}):", e, file=sys.stderr)
            if attempt < retries:
                time.sleep(delay)
            else:
                raise

# ---------------------------------------------------------
# COSINE SIMILARITY
# ---------------------------------------------------------
def cosine(a, b):
    """Calculate cosine similarity between two vectors"""
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

# ---------------------------------------------------------
# RAG SEARCH
# ---------------------------------------------------------
def rag_search(question, top_k=RAG_TOP_K):
    """Search for relevant law chunks using RAG"""
    if not os.path.exists(DB_PATH):
        print(f"{Colors.FAIL}[ERROR] Database not found: {DB_PATH}{Colors.ENDC}", file=sys.stderr)
        return []

    # Show loading animation while connecting to DB
    import threading
    stop_loading = threading.Event()

    def animate():
        frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        idx = 0
        while not stop_loading.is_set():
            print(f"\r{Colors.OKCYAN}{frames[idx % len(frames)]} Loading database...{Colors.ENDC}", end="", file=sys.stderr)
            sys.stderr.flush()
            idx += 1
            stop_loading.wait(0.08)
        print(f"\r{' ' * 30}\r", end="", file=sys.stderr)
        sys.stderr.flush()

    anim_thread = threading.Thread(target=animate)
    anim_thread.start()

    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT chunk, embedding FROM law").fetchall()
    conn.close()

    stop_loading.set()
    anim_thread.join()

    if not rows:
        print(f"{Colors.WARNING}[WARN] No chunks found in database{Colors.ENDC}", file=sys.stderr)
        return []

    print(f"{Colors.OKCYAN}📚 Searching {len(rows)} legal chunks...{Colors.ENDC}", file=sys.stderr)

    # Show loading for embedding
    stop_loading = threading.Event()
    anim_thread = threading.Thread(target=lambda: animate_with_message("🔍 Generating query embedding", stop_loading))
    anim_thread.start()

    q_emb = embed(question)

    stop_loading.set()
    anim_thread.join()

    scored = []
    for chunk, emb in rows:
        emb_vec = pickle.loads(emb)
        score = cosine(q_emb, emb_vec)
        scored.append((score, chunk))

    scored = sorted(scored, reverse=True)[:top_k]

    print(f"{Colors.OKGREEN}✓ Found {len(scored)} relevant legal texts{Colors.ENDC}", file=sys.stderr)
    for i, (score, chunk) in enumerate(scored):
        preview = chunk[:80].replace('\n', ' ')
        confidence = "High" if score > 0.7 else "Medium" if score > 0.5 else "Low"
        print(f"{Colors.OKBLUE}  [{i+1}] {confidence} ({score:.3f}){Colors.ENDC} | {preview}...", file=sys.stderr)

    return scored

# ---------------------------------------------------------
# LLM QUERY
# ---------------------------------------------------------
def llm_query(prompt, timeout_sec=LLM_TIMEOUT):
    """Query Ollama LLM"""
    print(f"{Colors.WARNING}🤖 Generating legal response...{Colors.ENDC}", file=sys.stderr)

    try:
        out = subprocess.check_output(
            ["ollama", "run", OLLAMA_MODEL],
            input=prompt.encode("utf-8"),
            stderr=subprocess.STDOUT,
            timeout=timeout_sec
        )
        return out.decode("utf-8", errors="ignore").strip()
    except subprocess.TimeoutExpired:
        return f"{Colors.FAIL}[ERROR] LLM timeout ({timeout_sec}s){Colors.ENDC}"
    except subprocess.CalledProcessError as e:
        return f"{Colors.FAIL}[ERROR] LLM error: {e.output.decode('utf-8', errors='ignore')}{Colors.ENDC}"
    except Exception as e:
        return f"{Colors.FAIL}[ERROR] Unexpected error: {str(e)}{Colors.ENDC}"

# ---------------------------------------------------------
# INTENT DETECTION
# ---------------------------------------------------------
def detect_intent(question):
    """Detect if question is legal, article lookup, or general"""
    import threading

    # Show analyzing animation
    stop_loading = threading.Event()
    anim_thread = threading.Thread(target=lambda: animate_with_message("🔍 Analyzing question", stop_loading))
    anim_thread.start()

    prompt = f"""
أنت مساعد ذكي.
حدد نية السؤال بدقة شديدة.

إذا كان السؤال متعلقًا بالقانون المصري، أو العقوبات، أو الجرائم، أو الدفاع الشرعي، أو تفسير المواد القانونية → أرجع LEGAL.

إذا كان السؤال يطلب مادة معينة رقمًا أو نصًا (مثل: مادة ٣٠٥، ما نص المادة) → أرجع ARTICLE.

إذا لم يكن قانونيًا → أرجع GENERAL.

السؤال:
{question}

أجب فقط بإحدى الكلمات الثلاث:
LEGAL
ARTICLE
GENERAL
    """

    result = llm_query(prompt).strip()

    stop_loading.set()
    anim_thread.join()

    if "LEGAL" in result:
        return "legal"
    if "ARTICLE" in result:
        return "article"
    return "general"

# ---------------------------------------------------------
# ANSWER WITH LAW (RAG)
# ---------------------------------------------------------
def answer_with_law(question):
    """Answer legal question using RAG + LLM"""
    print(f"{Colors.WARNING}[INFO] Legal question detected: {question[:80]}...{Colors.ENDC}", file=sys.stderr)

    try:
        rag_results = rag_search(question, top_k=5)
    except Exception as e:
        return f"[ERROR] RAG search failed: {str(e)}"

    if not rag_results:
        return "لم يتم العثور على أي نص قانوني متعلق بالسؤال."

    context = "\n\n".join([chunk for score, chunk in rag_results])

    # Limit context size
    if len(context) > 2000:
        context = context[:2000]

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

    return llm_query(prompt, timeout_sec=180)

# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------
def main():
    print(f"{Colors.BOLD}{Colors.HEADER}")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║                                                          ║")
    print("║               🏛️  MrLawyer v1.0  🏛️                     ║")
    print("║          Egyptian Law AI - محامي القانون المصري          ║")
    print("║                                                          ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}")
    print()

    if len(sys.argv) > 1:
        # Single question mode
        question = " ".join(sys.argv[1:])
        print(f"{Colors.BOLD}السؤال:{Colors.ENDC} {question}")
        print()

        intent = detect_intent(question)
        print(f"{Colors.OKCYAN}[نوع السؤال: {intent}]{Colors.ENDC}", file=sys.stderr)
        print()

        if intent == "legal":
            answer = answer_with_law(question)
        else:
            answer = llm_query(question)

        print(f"{Colors.BOLD}{Colors.OKGREEN}الإجابة:{Colors.ENDC}")
        print(f"{Colors.OKCYAN}" + "─" * 60 + f"{Colors.ENDC}")
        print(answer)
        print(f"{Colors.OKCYAN}" + "─" * 60 + f"{Colors.ENDC}")

    else:
        # Interactive mode
        print(f"{Colors.OKGREEN}وضع تفاعلي - اكتب 'exit' للخروج{Colors.ENDC}")
        print()

        while True:
            try:
                question = input(f"\n{Colors.BOLD}سؤالك القانوني:{Colors.ENDC} ").strip()

                if question.lower() in ["exit", "quit", "خروج"]:
                    print(f"{Colors.OKGREEN}وداعاً!{Colors.ENDC}")
                    break

                if not question:
                    continue

                intent = detect_intent(question)
                print(f"{Colors.OKCYAN}[نوع السؤال: {intent}]{Colors.ENDC}")

                if intent == "legal":
                    answer = answer_with_law(question)
                else:
                    answer = llm_query(question)

                print(f"\n{Colors.BOLD}{Colors.OKGREEN}الإجابة:{Colors.ENDC}")
                print(f"{Colors.OKCYAN}" + "─" * 60 + f"{Colors.ENDC}")
                print(answer)
                print(f"{Colors.OKCYAN}" + "─" * 60 + f"{Colors.ENDC}")

            except KeyboardInterrupt:
                print(f"\n\n{Colors.OKGREEN}وداعاً!{Colors.ENDC}")
                break
            except Exception as e:
                print(f"\n{Colors.FAIL}[خطأ] {str(e)}{Colors.ENDC}", file=sys.stderr)

if __name__ == "__main__":
    main()
