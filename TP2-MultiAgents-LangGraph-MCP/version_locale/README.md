# Atelier 03 - LangGraph + MCP en local

## 1. Installation
    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt

## 2. LLM local avec Ollama (aucune cle API)
    # installer Ollama : https://ollama.com
    ollama pull qwen2.5:7b           # ou llama3.1:8b (doit supporter le tool calling)
    ollama serve                     # si pas deja lance

## 3. Tester le serveur MCP seul (sans LLM)
    python test_mcp_server.py

## 4. Lancer le systeme multi-agents
    python atelier03_local.py --scenario 3          # 1 a 5, voir le PDF
    python atelier03_local.py --question "Compare Casablanca et Rabat"
    python atelier03_local.py --scenario 5 --auto-approve   # ou --auto-reject

Sans option de validation, le script vous demande "Approuver ? (oui/non)".

## Utiliser Groq a la place d'Ollama
    export LLM_PROVIDER=groq GROQ_API_KEY=... LLM_MODEL=llama-3.3-70b-versatile

## Autre modele Ollama
    export LLM_MODEL=llama3.1:8b
