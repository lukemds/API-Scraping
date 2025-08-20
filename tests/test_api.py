#!/usr/bin/env python3
"""
Script de teste para demonstrar o uso da API de Scraping
"""

import requests
import json
import time
from typing import Dict, Any

class ScrapingAPITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        
    def test_health_check(self) -> bool:
        """Testar endpoint de health check"""
        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("✅ Health check: OK")
                return True
            else:
                print(f"❌ Health check: Erro {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Health check: Erro de conexão - {e}")
            return False
    
    def test_basic_scraping(self) -> bool:
        """Testar scraping básico"""
        try:
            url = f"{self.base_url}/scrape"
            data = {
                "url": "https://httpbin.org/html",
                "selectors": {
                    "title": "h1",
                    "paragraph": "p"
                }
            }
            
            response = requests.post(url, json=data)
            if response.status_code == 200:
                result = response.json()
                print("✅ Scraping básico: OK")
                print(f"   Dados extraídos: {json.dumps(result['data'], indent=2, ensure_ascii=False)}")
                return True
            else:
                print(f"❌ Scraping básico: Erro {response.status_code}")
                print(f"   Resposta: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Scraping básico: Erro - {e}")
            return False
    
    def test_async_scraping(self) -> bool:
        """Testar scraping assíncrono"""
        try:
            # Iniciar scraping assíncrono
            url = f"{self.base_url}/scrape-async"
            data = {
                "url": "https://httpbin.org/html",
                "wait_time": 2
            }
            
            response = requests.post(url, json=data)
            if response.status_code == 200:
                task_id = response.json()["task_id"]
                print(f"✅ Scraping assíncrono iniciado: {task_id}")
                
                # Aguardar conclusão
                max_attempts = 10
                for attempt in range(max_attempts):
                    time.sleep(1)
                    status_response = requests.get(f"{self.base_url}/task/{task_id}")
                    
                    if status_response.status_code == 200:
                        status = status_response.json()
                        if status["status"] == "completed":
                            print("✅ Scraping assíncrono: Concluído")
                            print(f"   Dados: {json.dumps(status['data'], indent=2, ensure_ascii=False)}")
                            return True
                        elif status["status"] == "error":
                            print(f"❌ Scraping assíncrono: Erro - {status['error']}")
                            return False
                        else:
                            print(f"⏳ Aguardando... Tentativa {attempt + 1}/{max_attempts}")
                    else:
                        print(f"❌ Erro ao verificar status: {status_response.status_code}")
                        return False
                
                print("❌ Scraping assíncrono: Timeout")
                return False
            else:
                print(f"❌ Scraping assíncrono: Erro {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Scraping assíncrono: Erro - {e}")
            return False
    
    def test_list_tasks(self) -> bool:
        """Testar listagem de tarefas"""
        try:
            response = requests.get(f"{self.base_url}/tasks")
            if response.status_code == 200:
                tasks = response.json()
                print(f"✅ Listagem de tarefas: OK ({tasks['total']} tarefas)")
                return True
            else:
                print(f"❌ Listagem de tarefas: Erro {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Listagem de tarefas: Erro - {e}")
            return False
    
    def test_scraping_without_selectors(self) -> bool:
        """Testar scraping sem seletores específicos"""
        try:
            url = f"{self.base_url}/scrape"
            data = {
                "url": "https://httpbin.org/html"
            }
            
            response = requests.post(url, json=data)
            if response.status_code == 200:
                result = response.json()
                print("✅ Scraping sem seletores: OK")
                print(f"   Título: {result['data'].get('title', 'N/A')}")
                print(f"   Headings: {len(result['data'].get('headings', []))} encontrados")
                return True
            else:
                print(f"❌ Scraping sem seletores: Erro {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Scraping sem seletores: Erro - {e}")
            return False
    
    def run_all_tests(self):
        """Executar todos os testes"""
        print("🚀 Iniciando testes da API de Scraping")
        print("=" * 50)
        
        tests = [
            ("Health Check", self.test_health_check),
            ("Scraping Básico", self.test_basic_scraping),
            ("Scraping sem Seletores", self.test_scraping_without_selectors),
            ("Scraping Assíncrono", self.test_async_scraping),
            ("Listagem de Tarefas", self.test_list_tasks),
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n🧪 Testando: {test_name}")
            print("-" * 30)
            
            if test_func():
                passed += 1
            else:
                print(f"❌ Teste '{test_name}' falhou")
        
        print("\n" + "=" * 50)
        print(f"📊 Resultados: {passed}/{total} testes passaram")
        
        if passed == total:
            print("🎉 Todos os testes passaram!")
        else:
            print("⚠️  Alguns testes falharam. Verifique se a API está rodando.")

def main():
    """Função principal"""
    print("🔧 Testador da API de Scraping")
    print("Certifique-se de que a API está rodando em http://localhost:8000")
    print()
    
    tester = ScrapingAPITester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()
