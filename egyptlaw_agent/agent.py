# -*- coding: utf-8 -*-
import threading
import subprocess
from mcp_client import MCPClient
import json
import re

client = MCPClient()

OLLAMA_MODEL = "qwen3:14b"  # auto set based on your machine


# ---------------------------------------------------------
# CALL OLLAMA MODEL
# ---------------------------------------------------------
def llm(prompt):
    out = subprocess.check_output(["ollama", "run", OLLAMA_MODEL], input=prompt.encode())
    return out.decode("utf-8")


# ---------------------------------------------------------
# INTENT DETECTION
# ---------------------------------------------------------
def detect_intent(question):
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

    result = llm(prompt).strip()

    if "LEGAL" in result:
        return "legal"
    if "ARTICLE" in result:
        return "article"
    return "general"



# ---------------------------------------------------------
# AGENT LOGIC
# ---------------------------------------------------------
def egypt_law_agent(question):

    intent = detect_intent(question)

    print(f"[AGENT] Intent detected: {intent}")

    # ---------------------------
    # 1. ARTICLE LOOKUP
    # ---------------------------
    if intent == "article":
        article_number = re.search(r"مادة\s*(\d+)", question).group(1)
        print(f"[AGENT] Looking up article {article_number}")

        matches = client.article_lookup(article_number)
        chunks = matches.get("matches", [])

        if not chunks:
            return "لم يتم العثور على المادة المطلوبة في قاعدة البيانات."

        context = "\n\n".join(chunks)
        response = llm(f"النص القانوني:\n{context}\n\nالسؤال:\n{question}")
        return response

    # ---------------------------
    # 2. LEGAL QUESTION → USE RAG
    # ---------------------------
    if intent == "legal":
        print("[AGENT] Using RAG to answer legal question...")
        rag_answer = client.answer_with_law(question)
        answer_text = rag_answer["answer"]

        # log it (currently not implemented on server)
        # client.log_case(question, answer_text)

        return answer_text

    # ---------------------------
    # 3. GENERAL QUESTION → direct LLM
    # ---------------------------
    print("[AGENT] General question → Using LLM only")
    return llm(question)


# ---------------------------------------------------------
# MAIN LOOP (CLI)
# ---------------------------------------------------------
if __name__ == "__main__":
    print("=====================================")
    print("   EGYPTIAN LAW AI AGENT (Ollama+RAG)")
    print("=====================================\n")

    while True:
        question = input("\nسؤالك القانوني: ").strip()

        if question in ["exit", "quit"]:
            break

        answer = egypt_law_agent(question)
        print("\n-------------------------------")
        print(answer)
        print("-------------------------------")
