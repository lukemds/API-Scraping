import sqlite3
import logging
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class Estabelecimento:
    """Classe para representar um estabelecimento"""
    id: str = None
    nome: str = ""
    cnpj: str = ""
    endereco: str = ""
    cidade: str = ""
    estado: str = ""
    cep: str = ""
    telefone: str = ""
    email: str = ""
    inscricao_estadual: str = ""
    inscricao_municipal: str = ""
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())

@dataclass
class NotaFiscal:
    """Classe para representar uma nota fiscal"""
    id: str = None
    numero: str = ""
    serie: str = ""
    data_emissao: str = ""
    protocolo: str = ""
    chave_acesso: str = ""
    estabelecimento_id: str = ""
    valor_total: float = 0.0
    valor_desconto: float = 0.0
    valor_pagar: float = 0.0
    forma_pagamento: str = ""
    tributos: float = 0.0
    qtd_itens: int = 0
    ambiente: str = ""
    versao_xml: str = ""
    versao_xslt: str = ""
    url_origem: str = ""
    data_consulta: str = ""
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())

@dataclass
class ItemNota:
    """Classe para representar um item da nota fiscal"""
    id: str = None
    nota_id: str = ""
    estabelecimento_id: str = ""
    descricao: str = ""
    codigo: str = ""
    quantidade: float = 0.0
    unidade: str = ""
    valor_unitario: float = 0.0
    valor_total: float = 0.0
    ordem: int = 0
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())

class DatabaseManager:
    def __init__(self, db_path: str = "data/notas_fiscais.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializar o banco de dados com as tabelas necessárias"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Tabela de estabelecimentos
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS estabelecimentos (
                        id TEXT PRIMARY KEY,
                        nome TEXT NOT NULL,
                        cnpj TEXT UNIQUE NOT NULL,
                        endereco TEXT,
                        cidade TEXT,
                        estado TEXT,
                        cep TEXT,
                        telefone TEXT,
                        email TEXT,
                        inscricao_estadual TEXT,
                        inscricao_municipal TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Tabela de notas fiscais
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS notas_fiscais (
                        id TEXT PRIMARY KEY,
                        numero TEXT NOT NULL,
                        serie TEXT NOT NULL,
                        data_emissao TEXT NOT NULL,
                        protocolo TEXT,
                        chave_acesso TEXT UNIQUE NOT NULL,
                        estabelecimento_id TEXT NOT NULL,
                        valor_total REAL NOT NULL,
                        valor_desconto REAL DEFAULT 0,
                        valor_pagar REAL NOT NULL,
                        forma_pagamento TEXT,
                        tributos REAL DEFAULT 0,
                        qtd_itens INTEGER NOT NULL,
                        ambiente TEXT,
                        versao_xml TEXT,
                        versao_xslt TEXT,
                        url_origem TEXT,
                        data_consulta TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (estabelecimento_id) REFERENCES estabelecimentos (id)
                    )
                ''')
                
                # Tabela de itens da nota
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS itens_nota (
                        id TEXT PRIMARY KEY,
                        nota_id TEXT NOT NULL,
                        estabelecimento_id TEXT NOT NULL,
                        descricao TEXT NOT NULL,
                        codigo TEXT,
                        quantidade REAL NOT NULL,
                        unidade TEXT NOT NULL,
                        valor_unitario REAL NOT NULL,
                        valor_total REAL NOT NULL,
                        ordem INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (nota_id) REFERENCES notas_fiscais (id),
                        FOREIGN KEY (estabelecimento_id) REFERENCES estabelecimentos (id)
                    )
                ''')
                
                # Índices para melhor performance
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_cnpj ON estabelecimentos(cnpj)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_chave_acesso ON notas_fiscais(chave_acesso)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_nota_id ON itens_nota(nota_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_estabelecimento_id ON notas_fiscais(estabelecimento_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_estabelecimento_id_itens ON itens_nota(estabelecimento_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_data_emissao ON notas_fiscais(data_emissao)')
                
                conn.commit()
                logger.info("Banco de dados inicializado com sucesso")
                
        except Exception as e:
            logger.error(f"Erro ao inicializar banco de dados: {e}")
            raise
    
    def buscar_ou_criar_estabelecimento(self, nome: str, cnpj: str, endereco: str = "") -> str:
        """Buscar estabelecimento por CNPJ ou criar se não existir"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Buscar por CNPJ
                cursor.execute(
                    "SELECT id FROM estabelecimentos WHERE cnpj = ?",
                    (cnpj,)
                )
                existing = cursor.fetchone()
                
                if existing:
                    logger.info(f"Estabelecimento {cnpj} já existe (ID: {existing[0]})")
                    return existing[0]
                
                # Extrair cidade e estado do endereço
                cidade = ""
                estado = ""
                if endereco:
                    # Padrão: RUA ..., ..., ..., CIDADE, ESTADO
                    partes = endereco.split(',')
                    if len(partes) >= 4:
                        cidade = partes[-2].strip()
                        estado = partes[-1].strip()
                
                # Criar novo estabelecimento
                estabelecimento_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO estabelecimentos (
                        id, nome, cnpj, endereco, cidade, estado
                    ) VALUES (?, ?, ?, ?, ?, ?)
                ''', (estabelecimento_id, nome, cnpj, endereco, cidade, estado))
                
                conn.commit()
                logger.info(f"Estabelecimento {nome} criado (ID: {estabelecimento_id})")
                return estabelecimento_id
                
        except Exception as e:
            logger.error(f"Erro ao buscar/criar estabelecimento: {e}")
            raise

    def buscar_estabelecimento_por_id(self, estabelecimento_id: str) -> Optional[Dict[str, Any]]:
        """Buscar estabelecimento por ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM estabelecimentos WHERE id = ?
                ''', (estabelecimento_id,))
                
                row = cursor.fetchone()
                if not row:
                    return None
                
                return {
                    'id': row[0],
                    'nome': row[1],
                    'cnpj': row[2],
                    'endereco': row[3],
                    'cidade': row[4],
                    'estado': row[5],
                    'cep': row[6],
                    'telefone': row[7],
                    'email': row[8],
                    'inscricao_estadual': row[9],
                    'inscricao_municipal': row[10],
                    'created_at': row[11]
                }
                
        except Exception as e:
            logger.error(f"Erro ao buscar estabelecimento: {e}")
            raise

    def listar_estabelecimentos(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Listar estabelecimentos com paginação"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, nome, cnpj, cidade, estado, created_at
                    FROM estabelecimentos
                    ORDER BY nome
                    LIMIT ? OFFSET ?
                ''', (limit, offset))
                
                rows = cursor.fetchall()
                estabelecimentos = []
                
                for row in rows:
                    estabelecimento_dict = {
                        'id': row[0],
                        'nome': row[1],
                        'cnpj': row[2],
                        'cidade': row[3],
                        'estado': row[4],
                        'created_at': row[5]
                    }
                    estabelecimentos.append(estabelecimento_dict)
                
                return estabelecimentos
                
        except Exception as e:
            logger.error(f"Erro ao listar estabelecimentos: {e}")
            raise

    def buscar_estabelecimentos_por_cidade(self, cidade: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Buscar estabelecimentos por cidade"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, nome, cnpj, cidade, estado, created_at
                    FROM estabelecimentos
                    WHERE UPPER(cidade) LIKE UPPER(?)
                    ORDER BY nome
                    LIMIT ? OFFSET ?
                ''', (f'%{cidade}%', limit, offset))
                
                rows = cursor.fetchall()
                estabelecimentos = []
                
                for row in rows:
                    estabelecimento_dict = {
                        'id': row[0],
                        'nome': row[1],
                        'cnpj': row[2],
                        'cidade': row[3],
                        'estado': row[4],
                        'created_at': row[5]
                    }
                    estabelecimentos.append(estabelecimento_dict)
                
                return estabelecimentos
                
        except Exception as e:
            logger.error(f"Erro ao buscar estabelecimentos por cidade: {e}")
            raise

    def buscar_itens_por_estabelecimento(self, estabelecimento_id: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Buscar itens por estabelecimento"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT i.id, i.nota_id, i.descricao, i.codigo, i.quantidade, i.unidade,
                           i.valor_unitario, i.valor_total, i.ordem, i.created_at,
                           n.numero as nota_numero, n.data_emissao
                    FROM itens_nota i
                    LEFT JOIN notas_fiscais n ON i.nota_id = n.id
                    WHERE i.estabelecimento_id = ?
                    ORDER BY i.created_at DESC
                    LIMIT ? OFFSET ?
                ''', (estabelecimento_id, limit, offset))
                
                rows = cursor.fetchall()
                itens = []
                
                for row in rows:
                    item_dict = {
                        'id': row[0],
                        'nota_id': row[1],
                        'descricao': row[2],
                        'codigo': row[3],
                        'quantidade': row[4],
                        'unidade': row[5],
                        'valor_unitario': row[6],
                        'valor_total': row[7],
                        'ordem': row[8],
                        'created_at': row[9],
                        'nota_numero': row[10],
                        'data_emissao': row[11]
                    }
                    itens.append(item_dict)
                
                return itens
                
        except Exception as e:
            logger.error(f"Erro ao buscar itens por estabelecimento: {e}")
            raise
    
    def buscar_itens_por_codigo(self, codigo: str, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Buscar itens por código do produto"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT i.id, i.nota_id, i.estabelecimento_id, i.descricao, i.codigo, i.quantidade, i.unidade,
                           i.valor_unitario, i.valor_total, i.ordem, i.created_at,
                           n.numero as nota_numero, n.data_emissao,
                           e.nome as estabelecimento_nome, e.cnpj as estabelecimento_cnpj
                    FROM itens_nota i
                    LEFT JOIN notas_fiscais n ON i.nota_id = n.id
                    LEFT JOIN estabelecimentos e ON i.estabelecimento_id = e.id
                    WHERE i.codigo = ?
                    ORDER BY i.created_at DESC
                    LIMIT ? OFFSET ?
                ''', (codigo, limit, offset))
                rows = cursor.fetchall()
                itens = []
                for row in rows:
                    item_dict = {
                        'id': row[0], 'nota_id': row[1], 'estabelecimento_id': row[2], 
                        'descricao': row[3], 'codigo': row[4], 'quantidade': row[5], 
                        'unidade': row[6], 'valor_unitario': row[7], 'valor_total': row[8], 
                        'ordem': row[9], 'created_at': row[10], 'nota_numero': row[11], 
                        'data_emissao': row[12], 'estabelecimento_nome': row[13], 
                        'estabelecimento_cnpj': row[14]
                    }
                    itens.append(item_dict)
                return itens
        except Exception as e:
            logger.error(f"Erro ao buscar itens por código: {e}")
            raise

    def salvar_nota_fiscal(self, nota: NotaFiscal, itens: List[ItemNota]) -> str:
        """Salvar nota fiscal e seus itens no banco de dados"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Verificar se a nota já existe
                cursor.execute(
                    "SELECT id FROM notas_fiscais WHERE chave_acesso = ?",
                    (nota.chave_acesso,)
                )
                existing = cursor.fetchone()
                
                if existing:
                    nota_id = existing[0]
                    logger.info(f"Nota fiscal {nota.chave_acesso} já existe no banco (ID: {nota_id})")
                    
                    # Verificar se já tem itens
                    cursor.execute("SELECT COUNT(*) FROM itens_nota WHERE nota_id = ?", (nota_id,))
                    count_itens = cursor.fetchone()[0]
                    
                    if count_itens == 0 and len(itens) > 0:
                        logger.info(f"Inserindo {len(itens)} itens para nota existente")
                        # Inserir itens da nota
                        for item in itens:
                            item_id = str(uuid.uuid4())
                            item.nota_id = nota_id
                            cursor.execute('''
                                INSERT INTO itens_nota (
                                    id, nota_id, estabelecimento_id, descricao, codigo, quantidade, unidade,
                                    valor_unitario, valor_total, ordem
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (
                                item_id, item.nota_id, nota.estabelecimento_id, item.descricao, item.codigo, item.quantidade,
                                item.unidade, item.valor_unitario, item.valor_total, item.ordem
                            ))
                        conn.commit()
                        logger.info(f"{len(itens)} itens inseridos para nota {nota_id}")
                    else:
                        logger.info(f"Nota já possui {count_itens} itens")
                    
                    return nota_id
                
                # Inserir nota fiscal
                nota_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO notas_fiscais (
                        id, numero, serie, data_emissao, protocolo, chave_acesso,
                        estabelecimento_id, valor_total, valor_desconto,
                        valor_pagar, forma_pagamento, tributos, qtd_itens,
                        ambiente, versao_xml, versao_xslt, url_origem, data_consulta
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    nota_id, nota.numero, nota.serie, nota.data_emissao, nota.protocolo,
                    nota.chave_acesso, nota.estabelecimento_id,
                    nota.valor_total, nota.valor_desconto, nota.valor_pagar,
                    nota.forma_pagamento, nota.tributos, nota.qtd_itens,
                    nota.ambiente, nota.versao_xml, nota.versao_xslt,
                    nota.url_origem, nota.data_consulta
                ))
                
                # Inserir itens da nota
                for item in itens:
                    item_id = str(uuid.uuid4())
                    item.nota_id = nota_id
                    cursor.execute('''
                        INSERT INTO itens_nota (
                            id, nota_id, estabelecimento_id, descricao, codigo, quantidade, unidade,
                            valor_unitario, valor_total, ordem
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        item_id, item.nota_id, nota.estabelecimento_id, item.descricao, item.codigo, item.quantidade,
                        item.unidade, item.valor_unitario, item.valor_total, item.ordem
                    ))
                
                conn.commit()
                logger.info(f"Nota fiscal {nota.chave_acesso} salva com {len(itens)} itens")
                return nota_id
                
        except Exception as e:
            logger.error(f"Erro ao salvar nota fiscal: {e}")
            raise
    
    def buscar_nota_por_chave(self, chave_acesso: str) -> Optional[Dict[str, Any]]:
        """Buscar nota fiscal por chave de acesso"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Buscar nota com dados do estabelecimento
                cursor.execute('''
                    SELECT n.*, e.nome as estabelecimento_nome, e.cnpj as estabelecimento_cnpj, 
                           e.endereco as estabelecimento_endereco, e.cidade as estabelecimento_cidade, 
                           e.estado as estabelecimento_estado
                    FROM notas_fiscais n
                    LEFT JOIN estabelecimentos e ON n.estabelecimento_id = e.id
                    WHERE n.chave_acesso = ?
                ''', (chave_acesso,))
                
                nota_row = cursor.fetchone()
                if not nota_row:
                    return None
                
                # Buscar itens da nota
                cursor.execute('''
                    SELECT * FROM itens_nota WHERE nota_id = ? ORDER BY ordem
                ''', (nota_row[0],))
                
                itens_rows = cursor.fetchall()
                
                # Converter para dicionário
                nota_dict = {
                    'id': nota_row[0],
                    'numero': nota_row[1],
                    'serie': nota_row[2],
                    'data_emissao': nota_row[3],
                    'protocolo': nota_row[4],
                    'chave_acesso': nota_row[5],
                    'estabelecimento_id': nota_row[6],
                    'valor_total': nota_row[7],
                    'valor_desconto': nota_row[8],
                    'valor_pagar': nota_row[9],
                    'forma_pagamento': nota_row[10],
                    'tributos': nota_row[11],
                    'qtd_itens': nota_row[12],
                    'ambiente': nota_row[13],
                    'versao_xml': nota_row[14],
                    'versao_xslt': nota_row[15],
                    'url_origem': nota_row[16],
                    'data_consulta': nota_row[17],
                    'created_at': nota_row[18],
                    'estabelecimento': {
                        'id': nota_row[6],
                        'nome': nota_row[19],
                        'cnpj': nota_row[20],
                        'endereco': nota_row[21],
                        'cidade': nota_row[22],
                        'estado': nota_row[23]
                    },
                    'itens': []
                }
                
                for item_row in itens_rows:
                    item_dict = {
                        'id': item_row[0],
                        'nota_id': item_row[1],
                        'descricao': item_row[2],
                        'codigo': item_row[3],
                        'quantidade': item_row[4],
                        'unidade': item_row[5],
                        'valor_unitario': item_row[6],
                        'valor_total': item_row[7],
                        'ordem': item_row[8],
                        'created_at': item_row[9]
                    }
                    nota_dict['itens'].append(item_dict)
                
                return nota_dict
                
        except Exception as e:
            logger.error(f"Erro ao buscar nota fiscal: {e}")
            raise
    
    def listar_notas(self, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Listar notas fiscais com paginação"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT n.id, n.numero, n.serie, n.data_emissao, e.nome as estabelecimento_nome,
                           n.valor_pagar, n.qtd_itens, n.created_at
                    FROM notas_fiscais n
                    LEFT JOIN estabelecimentos e ON n.estabelecimento_id = e.id
                    ORDER BY n.created_at DESC
                    LIMIT ? OFFSET ?
                ''', (limit, offset))
                
                rows = cursor.fetchall()
                notas = []
                
                for row in rows:
                    nota_dict = {
                        'id': row[0],
                        'numero': row[1],
                        'serie': row[2],
                        'data_emissao': row[3],
                        'estabelecimento': row[4],
                        'valor_pagar': row[5],
                        'qtd_itens': row[6],
                        'created_at': row[7]
                    }
                    notas.append(nota_dict)
                
                return notas
                
        except Exception as e:
            logger.error(f"Erro ao listar notas fiscais: {e}")
            raise
    
    def estatisticas(self) -> Dict[str, Any]:
        """Obter estatísticas do banco de dados"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total de notas
                cursor.execute("SELECT COUNT(*) FROM notas_fiscais")
                total_notas = cursor.fetchone()[0]
                
                # Total de itens
                cursor.execute("SELECT COUNT(*) FROM itens_nota")
                total_itens = cursor.fetchone()[0]
                
                # Valor total
                cursor.execute("SELECT SUM(valor_pagar) FROM notas_fiscais")
                valor_total = cursor.fetchone()[0] or 0
                
                # Média por nota
                media_por_nota = valor_total / total_notas if total_notas > 0 else 0
                
                # Última nota
                cursor.execute("SELECT created_at FROM notas_fiscais ORDER BY created_at DESC LIMIT 1")
                ultima_nota = cursor.fetchone()
                ultima_nota_data = ultima_nota[0] if ultima_nota else None
                
                return {
                    'total_notas': total_notas,
                    'total_itens': total_itens,
                    'valor_total': valor_total,
                    'media_por_nota': media_por_nota,
                    'ultima_nota': ultima_nota_data
                }
                
        except Exception as e:
            logger.error(f"Erro ao obter estatísticas: {e}")
            raise
