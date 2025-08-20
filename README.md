# API de Scraping

Uma API moderna e robusta para realizar web scraping de diferentes sites, construída com FastAPI e Python.

## 🚀 Funcionalidades

- **Scraping Básico**: Extração de dados usando requests e BeautifulSoup
- **Processamento de NFCe**: Extração automática de dados de notas fiscais eletrônicas
- **Detecção Automática de Estado**: Sistema inteligente que detecta o estado da NFCe pela URL
- **Sistema Modular**: Arquitetura extensível para suporte a diferentes estados
- **UUIDs Únicos**: Identificadores únicos para todas as entidades
- **Documentação Automática**: Swagger UI integrado
- **CORS Habilitado**: Pronto para uso com frontends

## 📋 Pré-requisitos

- Python 3.8+
- Chrome/Chromium (para scraping com Selenium)

## 🛠️ Instalação

1. **Clone o repositório:**
```bash
git clone <seu-repositorio>
cd API-Scraping
```

2. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

3. **Configure as variáveis de ambiente (opcional):**
```bash
cp .env.example .env
# Edite o arquivo .env conforme necessário
```

## 🚀 Como Executar

### Desenvolvimento
```bash
python main.py
```

### Produção
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

A API estará disponível em: `http://localhost:8000`

## 📚 Documentação da API

Após iniciar o servidor, acesse:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🔧 Endpoints da API

### 📋 Geral
- `GET /` - Informações da API
- `GET /health` - Status da API

### 🌐 Scraping
- `POST /scrape` - Scraping básico de websites

### 📄 NFCe
- `POST /nfce/processar` - Processar nota fiscal eletrônica
- `GET /nfce/buscar/{chave_acesso}` - Buscar NFCe por chave de acesso
- `GET /nfce/listar` - Listar todas as NFCes
- `GET /nfce/estatisticas` - Estatísticas das NFCes

### 🏢 Estabelecimentos
- `GET /estabelecimentos/listar` - Listar estabelecimentos
- `GET /estabelecimentos/buscar/{id}` - Buscar estabelecimento por ID
- `GET /estabelecimentos/cidade/{cidade}` - Buscar estabelecimentos por cidade
- `GET /estabelecimentos/{estabelecimento_id}/itens` - Buscar itens por estabelecimento

### 📦 Itens
- `GET /itens/codigo/{codigo}` - Buscar itens por código do produto

**Exemplo de requisição para scraping:**
```json
{
  "url": "https://exemplo.com",
  "selectors": {
    "titulo": "h1",
    "preco": ".price",
    "descricao": ".description"
  },
  "wait_time": 2
}
```

**Exemplo de requisição para processar NFCe:**
```json
{
  "url": "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250777172161000197650180001579611881738440|2|1|1|DF8C0C6E260CA3B2150F6D8CBED18F5D9771806C"
}
```

## 🏛️ Detecção Automática de Estado

O sistema automaticamente detecta o estado da NFCe baseado na URL fornecida:

### Estados Suportados
- **Paraná (PR)**: `https://www.fazenda.pr.gov.br/nfce/qrcode?p=...`

### Estados Reconhecidos (não implementados ainda)
- São Paulo (SP): `https://www.fazenda.sp.gov.br/...`
- Rio de Janeiro (RJ): `https://www.fazenda.rj.gov.br/...`
- Rio Grande do Sul (RS): `https://www.fazenda.rs.gov.br/...`
- Minas Gerais (MG): `https://www.fazenda.mg.gov.br/...`
- E todos os outros estados brasileiros

### Como Funciona
1. A URL é analisada automaticamente
2. O sistema detecta o domínio (ex: `fazenda.pr.gov.br`)
3. O parser específico do estado é selecionado
4. Se o estado não for suportado, retorna erro 400

## 💡 Exemplos de Uso

### Exemplo 1: Scraping Básico
```python
import requests

url = "http://localhost:8000/scrape"
data = {
    "url": "https://exemplo.com",
    "selectors": {
        "titulo": "h1",
        "links": "a[href]"
    }
}

response = requests.post(url, json=data)
print(response.json())
```

### Exemplo 2: Processar NFCe
```python
import requests

url = "http://localhost:8000/nfce/processar"
data = {
    "url": "https://www.fazenda.pr.gov.br/nfce/qrcode?p=41250777172161000197650180001579611881738440|2|1|1|DF8C0C6E260CA3B2150F6D8CBED18F5D9771806C"
}

response = requests.post(url, json=data)
result = response.json()
print(f"NFCe processada: {result['dados_nota']['numero']}")
print(f"Estabelecimento: {result['dados_nota']['estabelecimento']}")
print(f"Valor: R$ {result['dados_nota']['valor_pagar']}")
```

### Exemplo 3: Buscar Estabelecimentos por Cidade
```python
import requests

url = "http://localhost:8000/estabelecimentos/cidade/Curitiba"
response = requests.get(url)
result = response.json()

print(f"Estabelecimentos encontrados em Curitiba: {result['total']}")
for estabelecimento in result['estabelecimentos']:
    print(f"- {estabelecimento['nome']} ({estabelecimento['cnpj']})")
```

### Exemplo 4: Buscar Itens por Código do Produto
```python
import requests

url = "http://localhost:8000/itens/codigo/1030486"
response = requests.get(url)
result = response.json()

print(f"Itens encontrados com código 1030486: {result['total']}")
for item in result['itens']:
    print(f"- {item['descricao']} - R$ {item['valor_unitario']} - {item['estabelecimento_nome']}")
```



## 🔧 Configuração

### Variáveis de Ambiente (.env)
```env
# Configurações do servidor
HOST=0.0.0.0
PORT=8000
DEBUG=False

# Configurações de scraping
DEFAULT_WAIT_TIME=2
REQUEST_TIMEOUT=30
MAX_RETRIES=3

# Configurações do Selenium
SELENIUM_HEADLESS=True
SELENIUM_WAIT_TIME=5

# Logging
LOG_LEVEL=INFO
```

## 🏗️ Estrutura do Projeto

```
API-Scraping/
├── main.py                    # Arquivo principal da API
├── requirements.txt           # Dependências Python
├── README.md                  # Este arquivo
├── env.example               # Exemplo de variáveis de ambiente
├── src/                      # Código fonte da aplicação
│   ├── __init__.py
│   ├── api/                  # Módulo da API
│   │   ├── __init__.py
│   │   └── app.py           # Aplicação FastAPI
│   ├── database/            # Módulo do banco de dados
│   │   ├── __init__.py
│   │   └── models.py        # Modelos e gerenciador do banco
│   ├── parsers/             # Módulo de parsers
│   │   ├── __init__.py
│   │   └── nfce_parser.py   # Parser de NFCe
│   └── scrapers/            # Módulo de scrapers
│       ├── __init__.py
│       └── advanced_scraper.py  # Scraper com Selenium
├── data/                    # Dados da aplicação
│   └── notas_fiscais.db    # Banco de dados SQLite
├── scripts/                 # Scripts utilitários
│   ├── check_db.py         # Verificar banco de dados
│   └── reset_db.py         # Resetar banco de dados
├── tests/                   # Testes da aplicação
│   ├── test_api.py         # Testes da API
│   ├── test_nfce.py        # Testes de NFCe
│   ├── test_simple.py      # Teste simples
│   └── test_complete.py    # Teste completo
└── docs/                    # Documentação
    └── database_schema.sql # Schema do banco de dados
```

## 🛡️ Considerações de Segurança

- **Rate Limiting**: Implemente rate limiting para evitar sobrecarga dos sites
- **User-Agent**: A API usa um User-Agent realista para evitar bloqueios
- **Timeouts**: Configurações de timeout para evitar travamentos
- **CORS**: Configurável para diferentes origens

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

Se você encontrar algum problema ou tiver dúvidas, abra uma issue no repositório.

## 🔄 Roadmap

- [ ] Cache de resultados
- [ ] Proxy rotation
- [ ] Captcha solving
- [ ] Database integration
- [ ] Authentication
- [ ] Rate limiting
- [ ] Webhook notifications
