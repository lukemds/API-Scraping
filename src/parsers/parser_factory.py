import re
from typing import Optional
from urllib.parse import urlparse
from .base_parser import BaseNFCeParser
from .nfce_parser import ParanáNFCeParser
import logging

logger = logging.getLogger(__name__)

class NFCeParserFactory:
    """Factory para criar parsers específicos por estado"""
    
    @staticmethod
    def detectar_estado(url: str) -> Optional[str]:
        """
        Detectar o estado a partir da URL da NFCe
        
        Args:
            url: URL da NFCe
            
        Returns:
            Sigla do estado (ex: 'PR', 'SP', 'RJ') ou None se não detectado
        """
        try:
            parsed_url = urlparse(url)
            hostname = parsed_url.netloc.lower()
            
            # Mapeamento de domínios para estados
            mapeamento_estados = {
                'www.fazenda.pr.gov.br': 'PR',
                'fazenda.pr.gov.br': 'PR',
                'www.fazenda.sp.gov.br': 'SP',
                'fazenda.sp.gov.br': 'SP',
                'www.fazenda.rj.gov.br': 'RJ',
                'fazenda.rj.gov.br': 'RJ',
                'www.fazenda.rs.gov.br': 'RS',
                'fazenda.rs.gov.br': 'RS',
                'www.fazenda.mg.gov.br': 'MG',
                'fazenda.mg.gov.br': 'MG',
                'www.fazenda.sc.gov.br': 'SC',
                'fazenda.sc.gov.br': 'SC',
                'www.fazenda.go.gov.br': 'GO',
                'fazenda.go.gov.br': 'GO',
                'www.fazenda.ba.gov.br': 'BA',
                'fazenda.ba.gov.br': 'BA',
                'www.fazenda.ce.gov.br': 'CE',
                'fazenda.ce.gov.br': 'CE',
                'www.fazenda.pe.gov.br': 'PE',
                'fazenda.pe.gov.br': 'PE',
                'www.fazenda.pa.gov.br': 'PA',
                'fazenda.pa.gov.br': 'PA',
                'www.fazenda.ma.gov.br': 'MA',
                'fazenda.ma.gov.br': 'MA',
                'www.fazenda.pi.gov.br': 'PI',
                'fazenda.pi.gov.br': 'PI',
                'www.fazenda.rn.gov.br': 'RN',
                'fazenda.rn.gov.br': 'RN',
                'www.fazenda.pb.gov.br': 'PB',
                'fazenda.pb.gov.br': 'PB',
                'www.fazenda.se.gov.br': 'SE',
                'fazenda.se.gov.br': 'SE',
                'www.fazenda.al.gov.br': 'AL',
                'fazenda.al.gov.br': 'AL',
                'www.fazenda.to.gov.br': 'TO',
                'fazenda.to.gov.br': 'TO',
                'www.fazenda.mt.gov.br': 'MT',
                'fazenda.mt.gov.br': 'MT',
                'www.fazenda.ms.gov.br': 'MS',
                'fazenda.ms.gov.br': 'MS',
                'www.fazenda.ro.gov.br': 'RO',
                'fazenda.ro.gov.br': 'RO',
                'www.fazenda.ac.gov.br': 'AC',
                'fazenda.ac.gov.br': 'AC',
                'www.fazenda.rr.gov.br': 'RR',
                'fazenda.rr.gov.br': 'RR',
                'www.fazenda.ap.gov.br': 'AP',
                'fazenda.ap.gov.br': 'AP',
                'www.fazenda.am.gov.br': 'AM',
                'fazenda.am.gov.br': 'AM',
                'www.fazenda.df.gov.br': 'DF',
                'fazenda.df.gov.br': 'DF',
            }
            
            estado = mapeamento_estados.get(hostname)
            
            if estado:
                logger.info(f"Estado detectado: {estado} para URL: {url}")
                return estado
            else:
                logger.warning(f"Estado não detectado para URL: {url}")
                return None
                
        except Exception as e:
            logger.error(f"Erro ao detectar estado da URL {url}: {e}")
            return None
    
    @staticmethod
    def criar_parser(url: str) -> Optional[BaseNFCeParser]:
        """
        Criar o parser apropriado baseado na URL
        
        Args:
            url: URL da NFCe
            
        Returns:
            Parser específico do estado ou None se não suportado
        """
        estado = NFCeParserFactory.detectar_estado(url)
        
        if not estado:
            logger.error(f"Não foi possível detectar o estado da URL: {url}")
            return None
        
        # Mapeamento de estados para classes de parser
        parsers = {
            'PR': ParanáNFCeParser,
            # Adicionar outros estados conforme implementados
            # 'SP': SãoPauloNFCeParser,
            # 'RJ': RioDeJaneiroNFCeParser,
            # etc...
        }
        
        parser_class = parsers.get(estado)
        
        if parser_class:
            logger.info(f"Parser criado para estado {estado}")
            return parser_class()
        else:
            logger.error(f"Parser não implementado para estado {estado}")
            return None

