# 📦 Installation Guide - MrLawyer v1.0

Complete installation instructions for the Egyptian Law AI Assistant.

---

## Prerequisites

- **Operating System**: macOS, Linux, or Windows (WSL recommended)
- **Python**: 3.8 or higher
- **Ollama**: Required for LLM and embeddings

---

## Step 1: Install Ollama

### macOS
```bash
brew install ollama
```

### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Windows
Download from [ollama.ai/download](https://ollama.ai/download)

---

## Step 2: Start Ollama and Download Models

```bash
# Start Ollama server (in a separate terminal)
ollama serve

# Download required models
ollama pull qwen3:14b
ollama pull nomic-embed-text
```

**Verify installation:**
```bash
ollama list
```

You should see:
```
NAME                    ID              SIZE
qwen3:14b              abc123...       8.0 GB
nomic-embed-text       def456...       274 MB
```

---

## Step 3: Clone/Download MrLawyer

```bash
cd ~/Desktop/tjw
# If you have the project, navigate to it
cd mr-lawyer
```

---

## Step 4: Install Python Dependencies

```bash
# Install required packages
pip3 install -r requirements.txt
```

This will install:
- `numpy` - For vector operations
- `pypdf` - For PDF text extraction

---

## Step 5: Build the Legal Database

**Important**: This step takes 15-30 minutes depending on your machine.

```bash
# Make the build script executable
chmod +x build_egypt_law_rag.sh

# Run the build script
./build_egypt_law_rag.sh
```

What this does:
1. ✅ Extracts text from `egypt_law.pdf` (Civil Code)
2. ✅ Adds Egyptian Penal Code articles 230-251
3. ✅ Creates 100-word chunks
4. ✅ Generates embeddings using Ollama (1000+ chunks)
5. ✅ Creates SQLite database with vectors

**Expected output:**
```
==============================================================
[1] Installing pypdf
==============================================================
[OK] pypdf ready

==============================================================
[2] Extracting text from PDF → egypt_law.txt
==============================================================
[OK] Page 1 extracted (2543 chars)
...

==============================================================
[5] Generating embeddings (via Ollama)
==============================================================
[INFO] Chunk size: 100
[INFO] Total chunks: 1275
[1/1275] Embedding chunk...
...
[OK] All chunks embedded and stored.

==============================================================
DONE! Egyptian Law DB ready with Penal Code Articles 230-251
==============================================================
```

---

## Step 6: Move Database to MCP Directory

```bash
cp egyptlaw.db egyptlaw_rag_mcp/db/
```

---

## Step 7: Configure Environment (Optional)

```bash
# Copy example config
cp .env.example .env

# Edit if needed
nano .env
```

**Default configuration:**
```env
DB_PATH=egyptlaw_rag_mcp/db/egyptlaw.db
OLLAMA_MODEL=qwen3:14b
OLLAMA_EMBED_MODEL=nomic-embed-text
RAG_TOP_K=5
LLM_TIMEOUT=180
```

---

## Step 8: Test Installation

```bash
# Test with a simple question
python3 egypt_law_cli.py "ما هي عقوبة القتل العمد؟"
```

**Expected output:**
```
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║               🏛️  MrLawyer v1.0  🏛️                     ║
║          Egyptian Law AI - محامي القانون المصري          ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

السؤال: ما هي عقوبة القتل العمد؟

[نوع السؤال: legal]
📚 Searching 1275 legal chunks...
✓ Found 5 relevant legal texts
🤖 Generating legal response...

الإجابة:
────────────────────────────────────────────────────────────
...
```

---

## Troubleshooting

### ❌ "Database not found"

```bash
# Check if database exists
ls -lh egyptlaw_rag_mcp/db/egyptlaw.db

# If missing, rebuild
./build_egypt_law_rag.sh
cp egyptlaw.db egyptlaw_rag_mcp/db/
```

### ❌ "Connection refused" (Ollama)

```bash
# Make sure Ollama is running
ollama serve

# In another terminal, test
curl http://localhost:11434/api/version
```

### ❌ "HTTP Error 500" during embedding

```bash
# Restart Ollama
pkill ollama
ollama serve

# The build script has retry logic (3 attempts)
```

### ❌ "ModuleNotFoundError: No module named 'numpy'"

```bash
pip3 install -r requirements.txt
```

### ❌ Build script takes too long

The embedding process is CPU-intensive. Expected times:
- **M1/M2 Mac**: 15-20 minutes
- **Intel Mac**: 25-35 minutes
- **Linux (good CPU)**: 20-30 minutes

You can reduce chunk size in the build script to speed it up (but may reduce quality).

---

## Verification Checklist

- [ ] Ollama installed and running (`ollama list`)
- [ ] Models downloaded (`qwen3:14b`, `nomic-embed-text`)
- [ ] Python packages installed (`pip3 list | grep numpy`)
- [ ] Database built (`ls egyptlaw_rag_mcp/db/egyptlaw.db`)
- [ ] CLI runs successfully (`python3 egypt_law_cli.py`)

---

## Next Steps

1. **Interactive Mode**: `python3 egypt_law_cli.py`
2. **Read the README**: `cat README.md`
3. **Add more laws**: See "Contributing" section in README

---

## System Requirements

- **Disk Space**: ~15 GB (10 GB for models, 5 GB for data)
- **RAM**: 8 GB minimum (16 GB recommended)
- **CPU**: Multi-core recommended for faster embedding

---

**Installation complete!** 🎉

For support, see `README.md` or check the Ollama documentation.
