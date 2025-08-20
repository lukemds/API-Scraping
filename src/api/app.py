from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Dict, Any
import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import logging
from database.models import DatabaseManager
from parsers.parser_factory import NFCeParserFactory

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="API de Scraping e NFCe",
    description="API para realizar web scraping e processamento de notas fiscais eletrônicas (NFCe)",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Geral",
            "description": "Endpoints gerais da API"
        },
        {
            "name": "Scraping",
            "description": "Endpoints para web scraping básico"
        },
        {
            "name": "NFCe",
            "description": "Endpoints para processamento de notas fiscais eletrônicas"
        },
        {
            "name": "Estabelecimentos",
            "description": "Endpoints para gerenciamento de estabelecimentos"
        }
    ]
)

# Configuração CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos Pydantic
class ScrapingRequest(BaseModel):
    url: HttpUrl
    selectors: Optional[Dict[str, str]] = None
    wait_time: Optional[int] = 2

class ScrapingResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: str
    url: str

class NFCeRequest(BaseModel):
    url: HttpUrl



# Inicializar banco de dados
db_manager = DatabaseManager()

@app.get("/", tags=["Geral"])
async def root():
    """Endpoint raiz da API"""
    return {
        "message": "API de Scraping e NFCe funcionando!",
                    "endpoints": {
                "scrape": "/scrape",
                "nfce_processar": "/nfce/processar",
                "nfce_buscar": "/nfce/buscar/{chave_acesso}",
                "nfce_listar": "/nfce/listar",
                "nfce_estatisticas": "/nfce/estatisticas",
                        "estabelecimentos_listar": "/estabelecimentos/listar",
        "estabelecimentos_buscar": "/estabelecimentos/buscar/{estabelecimento_id}",
        "estabelecimentos_cidade": "/estabelecimentos/cidade/{cidade}",
        "estabelecimentos_itens": "/estabelecimentos/{estabelecimento_id}/itens",
        "itens_codigo": "/itens/codigo/{codigo}",
                "health": "/health",
                "docs": "/docs"
            }
    }

@app.get("/health", tags=["Geral"])
async def health_check():
    """Verificar status da API"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/scrape", response_model=ScrapingResponse, tags=["Scraping"])
async def scrape_website(request: ScrapingRequest):
    """
    Realizar scraping de uma URL específica
    """
    try:
        logger.info(f"Iniciando scraping de: {request.url}")
        
        # Configurar headers para simular um navegador
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Fazer a requisição
        response = requests.get(str(request.url), headers=headers, timeout=30)
        response.raise_for_status()
        
        # Imprimir todo o HTML no console
        print("=" * 80)
        print(f"🌐 HTML COMPLETO DA URL: {request.url}")
        print("=" * 80)
        print(response.text)
        print("=" * 80)
        print("✅ HTML impresso no console!")
        print("=" * 80)
        
        # Parsear o HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extrair dados baseados nos seletores fornecidos
        scraped_data = {}
        
        if request.selectors:
            for key, selector in request.selectors.items():
                elements = soup.select(selector)
                if elements:
                    if len(elements) == 1:
                        scraped_data[key] = elements[0].get_text(strip=True)
                    else:
                        scraped_data[key] = [elem.get_text(strip=True) for elem in elements]
                else:
                    scraped_data[key] = None
        else:
            # Se não houver seletores específicos, extrair informações básicas
            scraped_data = {
                "title": soup.title.string if soup.title else None,
                "meta_description": soup.find("meta", {"name": "description"})["content"] if soup.find("meta", {"name": "description"}) else None,
                "headings": [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"])],
                "links": [a.get("href") for a in soup.find_all("a", href=True)][:10],  # Primeiros 10 links
                "text_content": soup.get_text()[:500] + "..." if len(soup.get_text()) > 500 else soup.get_text()
            }
        
        result = ScrapingResponse(
            success=True,
            data=scraped_data,
            timestamp=datetime.now().isoformat(),
            url=str(request.url)
        )
        
        logger.info(f"Scraping concluído com sucesso para: {request.url}")
        return result
        
    except requests.RequestException as e:
        logger.error(f"Erro na requisição: {e}")
        raise HTTPException(status_code=400, detail=f"Erro ao acessar a URL: {str(e)}")
    except Exception as e:
        logger.error(f"Erro inesperado: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")



@app.post("/nfce/processar", tags=["NFCe"])
async def processar_nfce(request: NFCeRequest):
    """
    Processar nota fiscal eletrônica e salvar no banco de dados
    """
    try:
        logger.info(f"Processando NFCe de: {request.url}")
        
        # Configurar headers para simular um navegador
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Fazer a requisição
        response = requests.get(str(request.url), headers=headers, timeout=30)
        response.raise_for_status()
        
        # Imprimir todo o HTML no console
        print("=" * 80)
        print(f"🌐 HTML COMPLETO DA URL: {request.url}")
        print("=" * 80)
        print(response.text)
        print("=" * 80)
        print("✅ HTML impresso no console!")
        print("=" * 80)
        
        # Detectar estado e criar parser apropriado
        parser = NFCeParserFactory.criar_parser(str(request.url))
        if not parser:
            raise HTTPException(status_code=400, detail="Estado não suportado ou não detectado")
        
        # Processar NFCe
        nota, itens, estabelecimento = parser.parse_html(response.text, str(request.url))
        
        # Salvar estabelecimento primeiro
        estabelecimento_id = db_manager.buscar_ou_criar_estabelecimento(
            estabelecimento.nome, 
            estabelecimento.cnpj, 
            estabelecimento.endereco
        )
        
        # Atualizar o ID do estabelecimento na nota
        nota.estabelecimento_id = estabelecimento_id
        
        # Salvar no banco de dados
        nota_id = db_manager.salvar_nota_fiscal(nota, itens)
        
        result = {
            "success": True,
            "nota_id": nota_id,
            "estabelecimento_id": estabelecimento_id,
            "dados_nota": {
                "numero": nota.numero,
                "serie": nota.serie,
                "estabelecimento": estabelecimento.nome,
                "cnpj": estabelecimento.cnpj,
                "valor_pagar": nota.valor_pagar,
                "qtd_itens": nota.qtd_itens,
                "chave_acesso": nota.chave_acesso
            },
            "itens_processados": len(itens),
            "timestamp": datetime.now().isoformat(),
            "url": str(request.url)
        }
        
        logger.info(f"NFCe processada com sucesso: {nota.numero}")
        return result
        
    except requests.RequestException as e:
        logger.error(f"Erro na requisição: {e}")
        raise HTTPException(status_code=400, detail=f"Erro ao acessar a URL: {str(e)}")
    except Exception as e:
        logger.error(f"Erro inesperado: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/nfce/buscar/{chave_acesso}", tags=["NFCe"])
async def buscar_nfce(chave_acesso: str):
    """
    Buscar nota fiscal por chave de acesso
    """
    try:
        nota = db_manager.buscar_nota_por_chave(chave_acesso)
        if not nota:
            raise HTTPException(status_code=404, detail="Nota fiscal não encontrada")
        
        return {
            "success": True,
            "nota": nota
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao buscar nota fiscal: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/nfce/listar", tags=["NFCe"])
async def listar_nfces(limit: int = 50, offset: int = 0):
    """
    Listar notas fiscais com paginação
    """
    try:
        notas = db_manager.listar_notas(limit, offset)
        return {
            "success": True,
            "notas": notas,
            "total": len(notas),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Erro ao listar notas fiscais: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/nfce/estatisticas", tags=["NFCe"])
async def estatisticas_nfce():
    """
    Obter estatísticas das notas fiscais
    """
    try:
        stats = db_manager.estatisticas()
        return {
            "success": True,
            "estatisticas": stats
        }
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/estabelecimentos/listar", tags=["Estabelecimentos"])
async def listar_estabelecimentos(limit: int = 50, offset: int = 0):
    """
    Listar estabelecimentos com paginação
    """
    try:
        estabelecimentos = db_manager.listar_estabelecimentos(limit, offset)
        return {
            "success": True,
            "estabelecimentos": estabelecimentos,
            "total": len(estabelecimentos),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Erro ao listar estabelecimentos: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/estabelecimentos/buscar/{estabelecimento_id}", tags=["Estabelecimentos"])
async def buscar_estabelecimento(estabelecimento_id: str):
    """
    Buscar estabelecimento por ID
    """
    try:
        estabelecimento = db_manager.buscar_estabelecimento_por_id(estabelecimento_id)
        if not estabelecimento:
            raise HTTPException(status_code=404, detail="Estabelecimento não encontrado")
        
        return {
            "success": True,
            "estabelecimento": estabelecimento
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao buscar estabelecimento: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/estabelecimentos/cidade/{cidade}", tags=["Estabelecimentos"])
async def buscar_estabelecimentos_por_cidade(cidade: str, limit: int = 50, offset: int = 0):
    """
    Buscar estabelecimentos por cidade
    """
    try:
        estabelecimentos = db_manager.buscar_estabelecimentos_por_cidade(cidade, limit, offset)
        return {
            "success": True,
            "estabelecimentos": estabelecimentos,
            "total": len(estabelecimentos),
            "cidade": cidade,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Erro ao buscar estabelecimentos por cidade: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/estabelecimentos/{estabelecimento_id}/itens", tags=["Estabelecimentos"])
async def buscar_itens_por_estabelecimento(estabelecimento_id: str, limit: int = 50, offset: int = 0):
    """
    Buscar itens por estabelecimento
    """
    try:
        itens = db_manager.buscar_itens_por_estabelecimento(estabelecimento_id, limit, offset)
        return {
            "success": True,
            "itens": itens,
            "total": len(itens),
            "estabelecimento_id": estabelecimento_id,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Erro ao buscar itens por estabelecimento: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

@app.get("/itens/codigo/{codigo}", tags=["Itens"])
async def buscar_itens_por_codigo(codigo: str, limit: int = 50, offset: int = 0):
    """
    Buscar itens por código do produto
    """
    try:
        itens = db_manager.buscar_itens_por_codigo(codigo, limit, offset)
        return {
            "success": True,
            "itens": itens,
            "codigo": codigo,
            "total": len(itens),
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Erro ao buscar itens por código: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
