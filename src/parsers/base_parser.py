from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
from bs4 import BeautifulSoup
from database.models import NotaFiscal, ItemNota, Estabelecimento
import logging
import re

logger = logging.getLogger(__name__)

class BaseNFCeParser(ABC):
    """Classe base para parsers de NFCe de diferentes estados"""
    
    def __init__(self):
        self.soup = None
    
    @abstractmethod
    def parse_html(self, html_content: str, url_origem: str) -> Tuple[NotaFiscal, List[ItemNota], Estabelecimento]:
        """Extrair dados da nota fiscal do HTML"""
        pass
    
    @abstractmethod
    def _extrair_dados_estabelecimento(self) -> Estabelecimento:
        """Extrair dados do estabelecimento"""
        pass
    
    @abstractmethod
    def _extrair_dados_nota(self, url_origem: str) -> NotaFiscal:
        """Extrair dados principais da nota fiscal"""
        pass
    
    @abstractmethod
    def _extrair_itens(self) -> List[ItemNota]:
        """Extrair itens da nota fiscal"""
        pass
    
    def _extrair_texto_seletor(self, seletor: str) -> str:
        """Extrair texto de um elemento usando seletor CSS"""
        try:
            elemento = self.soup.select_one(seletor)
            return elemento.get_text(strip=True) if elemento else ""
        except Exception as e:
            logger.warning(f"Erro ao extrair texto do seletor {seletor}: {e}")
            return ""
    
    def _extrair_texto_regex(self, texto: str, padrao: str) -> str:
        """Extrair texto usando regex"""
        try:
            match = re.search(padrao, texto)
            return match.group(1) if match else ""
        except Exception as e:
            logger.warning(f"Erro ao extrair texto com regex {padrao}: {e}")
            return ""

