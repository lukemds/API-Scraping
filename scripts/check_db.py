import sqlite3
import json

def check_database():
    print("🔍 Verificando banco de dados SQLite")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect("data/notas_fiscais.db")
        cursor = conn.cursor()
        
        # Verificar tabelas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"📋 Tabelas encontradas: {[table[0] for table in tables]}")
        
        # Verificar estabelecimentos
        cursor.execute("SELECT COUNT(*) FROM estabelecimentos")
        count_estabelecimentos = cursor.fetchone()[0]
        print(f"🏢 Total de estabelecimentos: {count_estabelecimentos}")
        
        if count_estabelecimentos > 0:
            cursor.execute("SELECT id, nome, cnpj, cidade, estado FROM estabelecimentos")
            estabelecimentos = cursor.fetchall()
            print("\n🏢 Estabelecimentos:")
            for est in estabelecimentos:
                print(f"   ID: {est[0]}, Nome: {est[1]}, CNPJ: {est[2]}, Cidade: {est[3]}, Estado: {est[4]}")
        
        # Verificar notas fiscais
        cursor.execute("SELECT COUNT(*) FROM notas_fiscais")
        count_notas = cursor.fetchone()[0]
        print(f"\n📄 Total de notas fiscais: {count_notas}")
        
        if count_notas > 0:
            cursor.execute("""
                SELECT n.id, n.numero, e.nome, n.valor_pagar, n.qtd_itens 
                FROM notas_fiscais n 
                LEFT JOIN estabelecimentos e ON n.estabelecimento_id = e.id
            """)
            notas = cursor.fetchall()
            print("\n📋 Notas fiscais:")
            for nota in notas:
                print(f"   ID: {nota[0]}, Número: {nota[1]}, Estabelecimento: {nota[2]}, Valor: R$ {nota[3]}, Itens: {nota[4]}")
        
        # Verificar itens
        cursor.execute("SELECT COUNT(*) FROM itens_nota")
        count_itens = cursor.fetchone()[0]
        print(f"\n📦 Total de itens: {count_itens}")
        
        if count_itens > 0:
            cursor.execute("SELECT nota_id, descricao, quantidade, valor_total FROM itens_nota LIMIT 5")
            itens = cursor.fetchall()
            print("\n📦 Primeiros 5 itens:")
            for item in itens:
                print(f"   Nota ID: {item[0]}, Descrição: {item[1][:50]}..., Qtd: {item[2]}, Valor: R$ {item[3]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro ao verificar banco: {e}")

if __name__ == "__main__":
    check_database()
