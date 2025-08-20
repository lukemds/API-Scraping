import sqlite3
import os

def reset_database():
    print("🔄 Resetando banco de dados...")
    
    try:
        # Remover arquivo do banco se existir
        db_path = "data/notas_fiscais.db"
        if os.path.exists(db_path):
            os.remove(db_path)
            print("✅ Arquivo do banco removido")
        
        # Criar diretório data se não existir
        os.makedirs("data", exist_ok=True)
        
        # Recriar banco
        import sys
        sys.path.insert(0, 'src')
        from database.models import DatabaseManager
        db_manager = DatabaseManager()
        print("✅ Banco de dados recriado com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro ao resetar banco: {e}")

if __name__ == "__main__":
    reset_database()
