#!/usr/bin/env bash
# StockSage AI — Quick Start Script
set -e

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}"
echo "  ╔═══════════════════════════════════════╗"
echo "  ║         StockSage AI  v1.0.0          ║"
echo "  ║  XGBoost · Ollama · Upstox · Streamlit║"
echo "  ╚═══════════════════════════════════════╝"
echo -e "${NC}"

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "❌ Python 3 not found. Install from https://python.org"
    exit 1
fi

PYTHON=$(command -v python3)
echo -e "${GREEN}✓ Python: $($PYTHON --version)${NC}"

# Create venv if not exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}→ Creating virtual environment...${NC}"
    $PYTHON -m venv venv
fi

# Activate
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install deps
echo -e "${YELLOW}→ Installing dependencies...${NC}"
pip install -r requirements.txt -q

# Check Ollama
if command -v ollama &>/dev/null; then
    echo -e "${GREEN}✓ Ollama found: $(ollama --version 2>/dev/null || echo 'installed')${NC}"
    # Check if any model is available
    MODELS=$(ollama list 2>/dev/null | tail -n +2 | awk '{print $1}' | head -3)
    if [ -z "$MODELS" ]; then
        echo -e "${YELLOW}⚠ No Ollama models found. Pulling llama3.2...${NC}"
        ollama pull llama3.2
    else
        echo -e "${GREEN}✓ Available models: $MODELS${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Ollama not found. AI analysis will use fallback mode.${NC}"
    echo -e "  Install: curl -fsSL https://ollama.com/install.sh | sh"
fi

echo ""
echo -e "${GREEN}🚀 Launching StockSage AI...${NC}"
echo -e "${CYAN}   → http://localhost:8501${NC}"
echo ""

streamlit run app.py
