#!/usr/bin/env python3
"""
API de Scraping - Arquivo Principal
Executa a aplicação FastAPI
"""

import uvicorn
import sys
import os

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api.app import app

if __name__ == "__main__":
    print("🚀 Iniciando API de Scraping...")
    print("📋 Endpoints disponíveis:")
    print("   - /docs (Swagger UI)")
    print("   - /redoc (ReDoc)")
    print("   - /nfce/processar (Processar NFCe)")
    print("   - /nfce/buscar/{chave} (Buscar NFCe)")
    print("   - /nfce/listar (Listar NFCes)")
    print("   - /nfce/estatisticas (Estatísticas)")
    print("=" * 50)
    
    uvicorn.run(
        "api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
