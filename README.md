# 🏛️ MrLawyer v1.0

**Egyptian Law AI Assistant** - محامي القانون المصري الذكي

A powerful AI-powered legal assistant for Egyptian law, combining RAG (Retrieval-Augmented Generation) with local LLMs via Ollama.

---

## ✨ Features

- 🔍 **Smart RAG Search** - Semantic search across Egyptian legal documents
- 🤖 **Local LLM** - Powered by Ollama (privacy-first, no cloud)
- 🎨 **Beautiful CLI** - Colorful terminal interface with animations
- 🌍 **Bilingual** - Arabic legal texts with Arabic/English interface
- ⚡ **Fast & Efficient** - Local embeddings and vector search
- 🔧 **Configurable** - Environment-based configuration

---

## 📋 Prerequisites

1. **Python 3.8+**
2. **Ollama** - Install from [ollama.ai](https://ollama.ai)
3. **Required Models:**
   ```bash
   ollama pull qwen3:14b
   ollama pull nomic-embed-text
   ```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install numpy
```

### 2. Build the Legal Database

```bash
# Make the build script executable
chmod +x build_egypt_law_rag.sh

# Run the build script (this will take some time)
./build_egypt_law_rag.sh
```

This will:
- Extract text from `egypt_law.pdf` (Civil Code)
- Add Egyptian Penal Code articles 230-251 (murder laws)
- Generate embeddings using Ollama
- Create SQLite database with vector embeddings

### 3. Copy the database to the MCP directory

```bash
cp egyptlaw.db egyptlaw_rag_mcp/db/
```

### 4. Run MrLawyer CLI

```bash
# Interactive mode
python3 egypt_law_cli.py

# Single question mode
python3 egypt_law_cli.py "ما هي عقوبة القتل العمد في مصر؟"
```

---

## ⚙️ Configuration

Create a `.env` file to customize settings:

```bash
cp .env.example .env
```

Edit `.env`:

```env
DB_PATH=egyptlaw_rag_mcp/db/egyptlaw.db
OLLAMA_MODEL=qwen3:14b
OLLAMA_EMBED_MODEL=nomic-embed-text
RAG_TOP_K=5
LLM_TIMEOUT=180
```

---

## 📚 Current Legal Coverage

### ✅ Available
- **Civil Code** (القانون المدني المصري)
  - Full text from PDF

- **Penal Code** (قانون العقوبات المصري) - Partial
  - Articles 230-251: Murder and Assault crimes

### 🔄 To Add
- Complete Penal Code PDF
- Commercial Code (القانون التجاري)
- Labor Law (قانون العمل)
- Other legal codes

---

## 🎯 Usage Examples

### Interactive Mode

```bash
python3 egypt_law_cli.py
```

```
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║               🏛️  MrLawyer v1.0  🏛️                     ║
║          Egyptian Law AI - محامي القانون المصري          ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

وضع تفاعلي - اكتب 'exit' للخروج

سؤالك القانوني: ما هي عقوبة القتل العمد؟
```

### Single Question Mode

```bash
python3 egypt_law_cli.py "ما هي القوانين المتعلقة بالقتل الخطأ؟"
```

---

## 🏗️ Architecture

```
┌─────────────────┐
│   User Query    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Intent Detection│ (Legal/Article/General)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  RAG Search     │ (Embedding + Cosine Similarity)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Top K Chunks   │ (Retrieved Legal Text)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   LLM Query     │ (Ollama Qwen3:14b)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Structured      │
│ Legal Answer    │
└─────────────────┘
```

---

## 📁 Project Structure

```
mr-lawyer/
├── egypt_law_cli.py          # Main CLI application
├── build_egypt_law_rag.sh    # Database builder script
├── egypt_law.pdf             # Egyptian Civil Code PDF
├── .env                      # Configuration file
├── .env.example              # Example configuration
├── README.md                 # This file
│
├── egyptlaw_agent/           # Agent components (legacy)
│   ├── agent.py
│   └── mcp_client.py
│
└── egyptlaw_rag_mcp/         # MCP Server (optional)
    ├── server.py
    └── db/
        └── egyptlaw.db       # Vector database
```

---

## 🔧 Troubleshooting

### Ollama Connection Error

```bash
# Make sure Ollama is running
ollama serve

# In another terminal, verify models are installed
ollama list
```

### Database Not Found

```bash
# Rebuild the database
./build_egypt_law_rag.sh

# Copy to the correct location
cp egyptlaw.db egyptlaw_rag_mcp/db/
```

### Embedding Errors

If you get HTTP 500 errors during embedding:
1. Restart Ollama: `pkill ollama && ollama serve`
2. The script has retry logic (3 attempts)
3. Check Ollama logs for details

---

## 🎨 CLI Colors

- 🟪 **Purple** - Header
- 🟦 **Blue** - Chunk scores
- 🟩 **Green** - Success messages
- 🟨 **Yellow** - Warnings
- 🔵 **Cyan** - RAG search info
- 🔴 **Red** - Errors

---

## 🚧 Roadmap

- [ ] Add complete Egyptian Penal Code
- [ ] Multi-PDF support in build script
- [ ] Citation tracking (show source articles)
- [ ] Export answers to PDF
- [ ] Web interface
- [ ] Case law database
- [ ] Legal document templates

---

## 📄 License

This project is for educational and research purposes. Legal advice should always be verified with a licensed attorney.

---

## 🤝 Contributing

To add more legal documents:

1. Add PDF to project directory
2. Update `build_egypt_law_rag.sh` to process it
3. Rebuild database
4. Test with relevant queries

---

## 📞 Support

For issues or questions:
- Create an issue in the repository
- Check Ollama documentation: [ollama.ai/docs](https://ollama.ai)

---

**Made with ❤️ for Egyptian Legal Research**

*Last updated: 2025-11-29*
