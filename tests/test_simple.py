import requests
import json

def test_nfce():
    base_url = "http://localhost:8000"
    
    # URL da NFCe real
    nfce_url = "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250876189406005438651130002335061009731310|2|1|1|B6752E33EA2CD2798500CFAE6553A281D31119EE"
    
    print("🧪 Testando API de NFCe")
    print("=" * 50)
    
    # Testar endpoint raiz
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Endpoint raiz: {response.status_code}")
        print(f"   Resposta: {response.json()}")
    except Exception as e:
        print(f"❌ Erro no endpoint raiz: {e}")
    
    # Testar processamento de NFCe
    try:
        print(f"\n📋 Processando NFCe: {nfce_url}")
        response = requests.post(f"{base_url}/nfce/processar", json={
            "url": nfce_url
        })
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("✅ NFCe processada com sucesso!")
            print(f"   ID da nota: {result.get('nota_id')}")
            print(f"   Dados: {json.dumps(result.get('dados_nota', {}), indent=2)}")
        else:
            print(f"❌ Erro: {response.text}")
            
    except Exception as e:
        print(f"❌ Erro ao processar NFCe: {e}")

if __name__ == "__main__":
    test_nfce()
