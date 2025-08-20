#!/usr/bin/env python3
"""
Script de inicialização rápida da API de Scraping
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

def check_python_version():
    """Verificar se a versão do Python é compatível"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        print(f"   Versão atual: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} - OK")
    return True

def install_requirements():
    """Instalar dependências"""
    print("📦 Instalando dependências...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependências instaladas com sucesso")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False

def check_dependencies():
    """Verificar se as dependências estão instaladas"""
    required_packages = [
        "fastapi", "uvicorn", "requests", "beautifulsoup4", 
        "selenium", "lxml", "pydantic", "python-dotenv"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Pacotes faltando: {', '.join(missing_packages)}")
        return False
    
    print("✅ Todas as dependências estão instaladas")
    return True

def start_server():
    """Iniciar o servidor da API"""
    print("🚀 Iniciando servidor da API...")
    print("   URL: http://localhost:8000")
    print("   Docs: http://localhost:8000/docs")
    print("   Pressione Ctrl+C para parar")
    print("-" * 50)
    
    try:
        # Usar uvicorn para iniciar o servidor
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Servidor parado pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")

def test_server():
    """Testar se o servidor está funcionando"""
    print("🧪 Testando servidor...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Servidor está funcionando!")
            return True
        else:
            print(f"❌ Servidor retornou status {response.status_code}")
            return False
    except requests.exceptions.RequestException:
        print("❌ Não foi possível conectar ao servidor")
        return False

def main():
    """Função principal"""
    print("🔧 Inicializador da API de Scraping")
    print("=" * 50)
    
    # Verificar versão do Python
    if not check_python_version():
        sys.exit(1)
    
    # Verificar se requirements.txt existe
    if not Path("requirements.txt").exists():
        print("❌ Arquivo requirements.txt não encontrado")
        sys.exit(1)
    
    # Verificar dependências
    if not check_dependencies():
        print("📦 Instalando dependências...")
        if not install_requirements():
            sys.exit(1)
    
    # Verificar se main.py existe
    if not Path("main.py").exists():
        print("❌ Arquivo main.py não encontrado")
        sys.exit(1)
    
    print("\n🎯 Tudo pronto! Iniciando servidor...")
    
    # Iniciar servidor
    start_server()

if __name__ == "__main__":
    main()
