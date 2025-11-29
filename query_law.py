# -*- coding: utf-8 -*-
import sqlite3
import pickle
import json
import urllib.request
import numpy as np
import subprocess
import sys
import datetime
import os

DB_FILE = "egyptlaw.db"

# ---------------------------------------------------------
# AUTO-DETECT BEST MODEL FROM OLLAMA
# ---------------------------------------------------------
def pick_best_model():
    try:
        out = subprocess.check_output(["ollama", "list"]).decode("utf-8")
        models = out.splitlines()
    except:
        print("ERROR: Cannot list Ollama models. Is Ollama running?")
        sys.exit(1)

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
        for line in models:
            if p in line:
                print("[MODEL] Using:", p)
                return p.strip().split(" ")[0]

    # fallback
    if len(models) > 1:
        m = models[1].split(" ")[0]
        print("[MODEL] Fallback:", m)
        return m

    print("ERROR: No usable model found.")
    sys.exit(1)


LLM_MODEL = pick_best_model()


# ---------------------------------------------------------
# EMBEDDING VIA OLLAMA HTTP API (Python 3.6 Safe)
# ---------------------------------------------------------
def embed(text):
    url = "http://localhost:11434/api/embeddings"
    payload = {"model": "nomic-embed-text", "prompt": text}
    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

    try:
        resp = urllib.request.urlopen(req)
        body = resp.read().decode("utf-8")
        j = json.loads(body)
    except Exception as e:
        print("Embedding error:", e)
        try:
            print("Raw response:", body)
        except:
            print("Raw response: NONE")
        sys.exit(1)

    if "embedding" not in j:
        print("ERROR: Ollama did not return embedding.")
        print("Response:", j)
        sys.exit(1)

    return j["embedding"]


# ---------------------------------------------------------
# COSINE SIMILARITY
# ---------------------------------------------------------
def cosine(a, b):
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# ---------------------------------------------------------
# SIMPLE KEYWORD FILTER (like real lawyers)
# ---------------------------------------------------------
def keyword_filter(question, rows):
    keywords = question.split()
    matches = []
    for chunk, emb in rows:
        for k in keywords:
            if k in chunk:
                matches.append((chunk, emb))
                break
    return matches


# ---------------------------------------------------------
# INTENT CLASSIFICATION (LLM)
# ---------------------------------------------------------
def classify_question(question):
    prompt = u"""
أنت مساعد قانوني. صنف السؤال التالي إلى أحد الأنواع:
- عقوبة
- تعريف
- إجراء
- مادة محددة
- مقارنة
- مسؤولية
- غير ذلك

السؤال:
%s

أجب بنوع واحد فقط.
""" % question

    out = subprocess.check_output(
        ["ollama", "run", LLM_MODEL],
        input=prompt.encode("utf-8")
    )
    return out.decode("utf-8").strip()


# ---------------------------------------------------------
# LOGGING
# ---------------------------------------------------------
def log_case(question, intent, retrieved_chunks):
    if not os.path.isdir("logs"):
        os.mkdir("logs")

    log = {
        "time": str(datetime.datetime.now()),
        "question": question,
        "intent": intent,
        "retrieved_articles": retrieved_chunks
    }

    with open("logs/cases.log", "a") as f:
        f.write(json.dumps(log, ensure_ascii=False) + "\n")


# ---------------------------------------------------------
# MAIN PIPELINE
# ---------------------------------------------------------
if len(sys.argv) < 2:
    print("Usage: python3 query_law.py \"سؤالك هنا\"")
    sys.exit(1)

question = sys.argv[1]

print("===================================")
print("      EGYPT LAWYER ENGINE")
print("===================================")
print("[QUESTION]", question)

# 1. CLASSIFY QUESTION
intent = classify_question(question)
print("[INTENT ]", intent)

# 2. LOAD DB
conn = sqlite3.connect(DB_FILE)
rows = conn.execute("SELECT chunk, embedding FROM law").fetchall()

# 3. KEYWORD FILTER (fast)
kw = keyword_filter(question, rows)

# 4. EMBEDDING SEARCH (deep)
q_emb = embed(question)

scored = []
for chunk, emb in rows:
    emb_vec = pickle.loads(emb)
    score = cosine(q_emb, emb_vec)
    scored.append((score, chunk))

# sort highest → lowest
scored = sorted(scored, reverse=True)[:5]

# combine keyword + embedding results
combined_chunks = [c for _, c in scored]
if len(kw) > 0:
    combined_chunks = combined_chunks + [c for c, _ in kw]

# keep unique
combined_chunks = list(dict.fromkeys(combined_chunks))

context = "\n\n".join(combined_chunks)

# 5. LOG CASE
log_case(question, intent, combined_chunks)

# 6. GENERATE LAWYER-GRADE ANSWER
prompt = u"""
أنت محام متخصص في القانون المصري.
استخدم النصوص القانونية التالية للإجابة:

%s

اكتب الإجابة بأسلوب محامٍ محترف كما يلي:
1. التعريف القانوني (إن وجد)
2. النصوص القانونية المسترجعة (رقم المادة + النص)
3. التحليل القانوني (الركن المادي + الركن المعنوي)
4. الاستثناءات والشروط
5. العقوبة النهائية
6. الخلاصة (الرأي القانوني)

السؤال:
%s
""" % (context, question)

subprocess.run(["ollama", "run", LLM_MODEL], input=prompt.encode("utf-8"))
