import requests
import json

def test_complete_nfce_api():
    base_url = "http://localhost:8000"
    
    # URL da NFCe real
    nfce_url = "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250876189406005438651130002335061009731310|2|1|1|B6752E33EA2CD2798500CFAE6553A281D31119EE"
    
    print("🚀 Teste Completo da API de NFCe")
    print("=" * 60)
    
    # 1. Testar endpoint raiz
    print("1️⃣ Testando endpoint raiz...")
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Status: {response.status_code}")
        data = response.json()
        print(f"   Endpoints disponíveis: {list(data['endpoints'].keys())}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # 2. Processar NFCe
    print(f"\n2️⃣ Processando NFCe...")
    try:
        response = requests.post(f"{base_url}/nfce/processar", json={"url": nfce_url})
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ NFCe processada com sucesso!")
            print(f"   ID da nota: {result['nota_id']}")
            print(f"   Número: {result['dados_nota']['numero']}")
            print(f"   Estabelecimento: {result['dados_nota']['estabelecimento']}")
            print(f"   CNPJ: {result['dados_nota']['cnpj']}")
            print(f"   Valor: R$ {result['dados_nota']['valor_pagar']}")
            print(f"   Itens: {result['dados_nota']['qtd_itens']}")
            print(f"   Chave de acesso: {result['dados_nota']['chave_acesso']}")
            
            chave_acesso = result['dados_nota']['chave_acesso']
        else:
            print(f"❌ Erro: {response.text}")
            return
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return
    
    # 3. Buscar nota por chave de acesso
    print(f"\n3️⃣ Buscando nota por chave de acesso...")
    try:
        response = requests.get(f"{base_url}/nfce/buscar/{chave_acesso}")
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 200:
            nota = response.json()['nota']
            print("✅ Nota encontrada no banco!")
            print(f"   Total de itens: {len(nota['itens'])}")
            
            # Mostrar alguns itens
            print("\n📦 Primeiros 5 itens:")
            for i, item in enumerate(nota['itens'][:5], 1):
                print(f"   {i}. {item['descricao'][:50]}... - R$ {item['valor_total']}")
        else:
            print(f"❌ Erro: {response.text}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # 4. Listar notas fiscais
    print(f"\n4️⃣ Listando notas fiscais...")
    try:
        response = requests.get(f"{base_url}/nfce/listar?limit=10")
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 200:
            lista = response.json()
            print(f"✅ Encontradas {lista['total']} notas")
            for nota in lista['notas']:
                print(f"   - Nota {nota['numero']}: {nota['estabelecimento']} - R$ {nota['valor_pagar']}")
        else:
            print(f"❌ Erro: {response.text}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # 5. Estatísticas
    print(f"\n5️⃣ Obtendo estatísticas...")
    try:
        response = requests.get(f"{base_url}/nfce/estatisticas")
        print(f"✅ Status: {response.status_code}")
        
        if response.status_code == 200:
            stats = response.json()['estatisticas']
            print("✅ Estatísticas obtidas!")
            print(f"   Total de notas: {stats['total_notas']}")
            print(f"   Total de itens: {stats['total_itens']}")
            print(f"   Valor total: R$ {stats['valor_total']:.2f}")
            print(f"   Média por nota: R$ {stats['media_por_nota']:.2f}")
            print(f"   Última nota: {stats['ultima_nota']}")
        else:
            print(f"❌ Erro: {response.text}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    print(f"\n🎉 Teste completo finalizado!")

if __name__ == "__main__":
    test_complete_nfce_api()
