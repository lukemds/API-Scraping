-- Estrutura do banco de dados para API de Scraping de NFCe
-- Este arquivo contém os comandos SQL para criar as tabelas

-- Tabela de notas fiscais
CREATE TABLE IF NOT EXISTS notas_fiscais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero TEXT NOT NULL,
    serie TEXT NOT NULL,
    data_emissao TEXT NOT NULL,
    protocolo TEXT,
    chave_acesso TEXT UNIQUE NOT NULL,
    estabelecimento TEXT NOT NULL,
    cnpj TEXT NOT NULL,
    endereco TEXT,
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de itens da nota
CREATE TABLE IF NOT EXISTS itens_nota (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nota_id INTEGER NOT NULL,
    descricao TEXT NOT NULL,
    codigo TEXT,
    quantidade REAL NOT NULL,
    unidade TEXT NOT NULL,
    valor_unitario REAL NOT NULL,
    valor_total REAL NOT NULL,
    ordem INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (nota_id) REFERENCES notas_fiscais (id)
);

-- Índices para melhor performance
CREATE INDEX IF NOT EXISTS idx_chave_acesso ON notas_fiscais(chave_acesso);
CREATE INDEX IF NOT EXISTS idx_nota_id ON itens_nota(nota_id);
CREATE INDEX IF NOT EXISTS idx_data_emissao ON notas_fiscais(data_emissao);

-- Exemplo de dados inseridos (baseado na NFCe processada)
INSERT INTO notas_fiscais (
    numero, serie, data_emissao, protocolo, chave_acesso,
    estabelecimento, cnpj, endereco, valor_total, valor_desconto,
    valor_pagar, forma_pagamento, tributos, qtd_itens,
    ambiente, versao_xml, versao_xslt, url_origem, data_consulta
) VALUES (
    '233506', '113', '02/08/2025 19:35:58', '141251230368826',
    '41250876189406005438651130002335061009731310',
    'CONDOR SUPER CENTER LTDA', '76.189.406/0054-38',
    'RUA FRANCISCO DEROSSO, 3300, , XAXIM, Curitiba, PR',
    236.90, 4.16, 232.74, 'Cartão de Crédito', 8.47, 22,
    'Produção', '4.00', '2.03',
    'https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250876189406005438651130002335061009731310|2|1|1|B6752E33EA2CD2798500CFAE6553A281D31119EE',
    '20/08/2025 13:20:17'
);

-- Exemplo de itens (primeiros 5 itens da NFCe)
INSERT INTO itens_nota (nota_id, descricao, codigo, quantidade, unidade, valor_unitario, valor_total, ordem) VALUES
(1, 'FILTRO DE PAPEL MELITTA 103 C30', '637546', 1.0, 'UN', 3.75, 3.75, 1),
(1, 'REQUEIJAO TIROL 0 LAC.180G', '1671767', 1.0, 'UN', 10.89, 10.89, 2),
(1, 'PEPINO SALADACAIPIRA KG', '17272', 0.805, 'KG', 6.99, 5.63, 3),
(1, 'TAPIOCA LOPES 500G', '1998012', 1.0, 'UN', 3.98, 3.98, 4),
(1, 'TAPIOCA LOPES 500G', '1998012', 1.0, 'UN', 3.98, 3.98, 5);

-- Consultas úteis para análise dos dados

-- Total de notas fiscais
SELECT COUNT(*) as total_notas FROM notas_fiscais;

-- Total de itens
SELECT COUNT(*) as total_itens FROM itens_nota;

-- Valor total de todas as notas
SELECT SUM(valor_pagar) as valor_total FROM notas_fiscais;

-- Média por nota
SELECT AVG(valor_pagar) as media_por_nota FROM notas_fiscais;

-- Notas por estabelecimento
SELECT estabelecimento, COUNT(*) as quantidade, SUM(valor_pagar) as valor_total
FROM notas_fiscais 
GROUP BY estabelecimento;

-- Itens mais vendidos
SELECT descricao, SUM(quantidade) as quantidade_total, SUM(valor_total) as valor_total
FROM itens_nota 
GROUP BY descricao 
ORDER BY quantidade_total DESC 
LIMIT 10;
