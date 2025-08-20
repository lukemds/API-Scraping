#!/usr/bin/env python3
"""
Script de teste para processar NFCe e salvar no banco de dados
"""

import requests
import json
import time

def test_nfce_processing():
    """Testar processamento de NFCe"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testando processamento de NFCe")
    print("=" * 50)
    
    # URL de exemplo de NFCe (a mesma que foi testada anteriormente)
    nfce_url = "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250876189406005438651130002335061009731310|2|1|1|B6752E33EA2CD2798500CFAE6553A281D31119EE"
    
    try:
        # Processar NFCe
        print("📋 Processando NFCe...")
        response = requests.post(f"{base_url}/nfce/processar", json={
            "url": nfce_url
        })
        
        if response.status_code == 200:
            result = response.json()
            print("✅ NFCe processada com sucesso!")
            print(f"   ID da nota: {result['nota_id']}")
            print(f"   Número: {result['dados_nota']['numero']}")
            print(f"   Estabelecimento: {result['dados_nota']['estabelecimento']}")
            print(f"   Valor: R$ {result['dados_nota']['valor_pagar']}")
            print(f"   Itens processados: {result['itens_processados']}")
            
            # Buscar nota por chave de acesso
            chave_acesso = result['dados_nota']['chave_acesso']
            print(f"\n🔍 Buscando nota por chave de acesso: {chave_acesso}")
            
            busca_response = requests.get(f"{base_url}/nfce/buscar/{chave_acesso}")
            if busca_response.status_code == 200:
                nota_completa = busca_response.json()
                print("✅ Nota encontrada no banco!")
                print(f"   Total de itens: {len(nota_completa['nota']['itens'])}")
                
                # Mostrar alguns itens
                print("\n📦 Primeiros 3 itens:")
                for i, item in enumerate(nota_completa['nota']['itens'][:3], 1):
                    print(f"   {i}. {item['descricao']} - R$ {item['valor_total']}")
            else:
                print("❌ Erro ao buscar nota no banco")
            
            # Listar notas
            print(f"\n📋 Listando notas fiscais...")
            listar_response = requests.get(f"{base_url}/nfce/listar?limit=5")
            if listar_response.status_code == 200:
                lista = listar_response.json()
                print(f"✅ Encontradas {lista['total']} notas")
                for nota in lista['notas']:
                    print(f"   - Nota {nota['numero']}: {nota['estabelecimento']} - R$ {nota['valor_pagar']}")
            
            # Estatísticas
            print(f"\n📊 Obtendo estatísticas...")
            stats_response = requests.get(f"{base_url}/nfce/estatisticas")
            if stats_response.status_code == 200:
                stats = stats_response.json()
                print("✅ Estatísticas obtidas!")
                print(f"   Total de notas: {stats['estatisticas']['total_notas']}")
                print(f"   Total de itens: {stats['estatisticas']['total_itens']}")
                print(f"   Valor total: R$ {stats['estatisticas']['valor_total']:.2f}")
                print(f"   Média por nota: R$ {stats['estatisticas']['media_por_nota']:.2f}")
            
        else:
            print(f"❌ Erro ao processar NFCe: {response.status_code}")
            print(f"   Resposta: {response.text}")
            
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

def test_multiple_nfces():
    """Testar processamento de múltiplas NFCes"""
    print("\n🧪 Testando processamento de múltiplas NFCes")
    print("=" * 50)
    
    # URLs de exemplo (você pode adicionar mais URLs aqui)
    urls = [
        "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250876189406005438651130002335061009731310|2|1|1|B6752E33EA2CD2798500CFAE6553A281D31119EE"
    ]
    
    base_url = "http://localhost:8000"
    
    for i, url in enumerate(urls, 1):
        print(f"📋 Processando NFCe {i}/{len(urls)}...")
        try:
            response = requests.post(f"{base_url}/nfce/processar", json={"url": url})
            if response.status_code == 200:
                result = response.json()
                print(f"✅ NFCe {i} processada: {result['dados_nota']['numero']}")
            else:
                print(f"❌ Erro na NFCe {i}: {response.status_code}")
        except Exception as e:
            print(f"❌ Erro na NFCe {i}: {e}")
        
        time.sleep(1)  # Pausa entre requisições

if __name__ == "__main__":
    print("🚀 Testador de Processamento de NFCe")
    print("Certifique-se de que a API está rodando em http://localhost:8000")
    print()
    
    # Teste básico
    test_nfce_processing()
    
    # Teste múltiplas NFCes
    test_multiple_nfces()
    
    print("\n🎉 Testes concluídos!")
