import requests
from bs4 import BeautifulSoup
import re

def debug_nfce_parser():
    print("🔍 Debug do Parser de NFCe")
    print("=" * 50)
    
    # URL da NFCe
    url = "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250876189406005438651130002335061009731310|2|1|1|B6752E33EA2CD2798500CFAE6553A281D31119EE"
    
    try:
        # Fazer requisição
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parsear HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Verificar se encontrou as linhas de itens
        rows = soup.find_all('tr', id=re.compile(r'Item \+\d+'))
        print(f"📋 Linhas de itens encontradas: {len(rows)}")
        
        if len(rows) > 0:
            print(f"✅ Primeira linha: {rows[0].get('id')}")
            
            # Verificar estrutura da primeira linha
            first_row = rows[0]
            print(f"\n🔍 Estrutura da primeira linha:")
            print(f"   ID: {first_row.get('id')}")
            
            # Verificar se tem span com classe txtTit2
            descricao_elem = first_row.find('span', class_='txtTit2')
            if descricao_elem:
                print(f"   ✅ Descrição encontrada: {descricao_elem.get_text(strip=True)}")
            else:
                print(f"   ❌ Descrição não encontrada")
            
            # Verificar se tem span com classe RCod
            codigo_elem = first_row.find('span', class_='RCod')
            if codigo_elem:
                print(f"   ✅ Código encontrado: {codigo_elem.get_text(strip=True)}")
            else:
                print(f"   ❌ Código não encontrado")
            
            # Verificar se tem span com classe Rqtd
            qtd_elem = first_row.find('span', class_='Rqtd')
            if qtd_elem:
                print(f"   ✅ Quantidade encontrada: {qtd_elem.get_text(strip=True)}")
            else:
                print(f"   ❌ Quantidade não encontrada")
            
            # Verificar se tem span com classe valor
            valor_elem = first_row.find('span', class_='valor')
            if valor_elem:
                print(f"   ✅ Valor encontrado: {valor_elem.get_text(strip=True)}")
            else:
                print(f"   ❌ Valor não encontrado")
                
        else:
            print("❌ Nenhuma linha de item encontrada!")
            
            # Tentar encontrar outras estruturas
            print("\n🔍 Tentando encontrar outras estruturas...")
            
            # Procurar por todas as linhas de tabela
            all_rows = soup.find_all('tr')
            print(f"   Total de linhas na tabela: {len(all_rows)}")
            
            # Procurar por spans com txtTit2
            tit2_spans = soup.find_all('span', class_='txtTit2')
            print(f"   Spans com classe txtTit2: {len(tit2_spans)}")
            
            if tit2_spans:
                print(f"   Primeiro span: {tit2_spans[0].get_text(strip=True)}")
            
            # Procurar por spans com valor
            valor_spans = soup.find_all('span', class_='valor')
            print(f"   Spans com classe valor: {len(valor_spans)}")
            
            if valor_spans:
                print(f"   Primeiro valor: {valor_spans[0].get_text(strip=True)}")
        
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    debug_nfce_parser()
