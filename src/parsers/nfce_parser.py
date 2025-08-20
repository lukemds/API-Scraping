import re
from bs4 import BeautifulSoup
from typing import Dict, List, Any, Optional, Tuple
from database.models import NotaFiscal, ItemNota, Estabelecimento
import logging

logger = logging.getLogger(__name__)

from .base_parser import BaseNFCeParser

class ParanáNFCeParser(BaseNFCeParser):
    """Parser para extrair dados de notas fiscais eletrônicas do Paraná"""
    
    def __init__(self):
        self.soup = None
    
    def parse_html(self, html_content: str, url_origem: str) -> Tuple[NotaFiscal, List[ItemNota], Estabelecimento]:
        """Extrair dados da nota fiscal do HTML"""
        try:
            self.soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extrair dados do estabelecimento
            estabelecimento = self._extrair_dados_estabelecimento()
            
            # Extrair dados da nota fiscal
            nota = self._extrair_dados_nota(url_origem)
            
            # Extrair itens da nota
            itens = self._extrair_itens()
            
            logger.info(f"Dados extraídos: Nota {nota.numero}, {len(itens)} itens, Estabelecimento: {estabelecimento.nome}")
            return nota, itens, estabelecimento
            
        except Exception as e:
            logger.error(f"Erro ao fazer parse do HTML: {e}")
            raise
    
    def _extrair_dados_estabelecimento(self) -> Estabelecimento:
        """Extrair dados do estabelecimento"""
        
        # Nome do estabelecimento
        nome = self._extrair_texto_seletor("#u20")
        
        # CNPJ
        cnpj = self._extrair_cnpj()
        
        # Endereço
        endereco = self._extrair_endereco()
        
        return Estabelecimento(
            nome=nome,
            cnpj=cnpj,
            endereco=endereco
        )

    def _extrair_dados_nota(self, url_origem: str) -> NotaFiscal:
        """Extrair dados principais da nota fiscal"""
        
        # Informações da nota
        numero, serie, data_emissao = self._extrair_info_nota()
        
        # Protocolo
        protocolo = self._extrair_protocolo()
        
        # Chave de acesso
        chave_acesso = self._extrair_chave_acesso()
        
        # Valores
        valor_total, valor_desconto, valor_pagar = self._extrair_valores()
        
        # Forma de pagamento
        forma_pagamento = self._extrair_forma_pagamento()
        
        # Tributos
        tributos = self._extrair_tributos()
        
        # Quantidade de itens
        qtd_itens = self._extrair_qtd_itens()
        
        # Informações técnicas
        ambiente, versao_xml, versao_xslt = self._extrair_info_tecnicas()
        
        # Data da consulta
        data_consulta = self._extrair_data_consulta()
        
        return NotaFiscal(
            numero=numero,
            serie=serie,
            data_emissao=data_emissao,
            protocolo=protocolo,
            chave_acesso=chave_acesso,
            estabelecimento_id=0,  # Será definido após salvar o estabelecimento
            valor_total=valor_total,
            valor_desconto=valor_desconto,
            valor_pagar=valor_pagar,
            forma_pagamento=forma_pagamento,
            tributos=tributos,
            qtd_itens=qtd_itens,
            ambiente=ambiente,
            versao_xml=versao_xml,
            versao_xslt=versao_xslt,
            url_origem=url_origem,
            data_consulta=data_consulta
        )
    
    def _extrair_itens(self) -> List[ItemNota]:
        """Extrair itens da nota fiscal"""
        itens = []
        
        # Encontrar todas as descrições de produtos
        descricoes = self.soup.find_all('span', class_='txtTit2')
        valores = self.soup.find_all('span', class_='valor')
        
        # Verificar se temos o mesmo número de descrições e valores
        if len(descricoes) != len(valores):
            logger.warning(f"Número de descrições ({len(descricoes)}) diferente de valores ({len(valores)})")
            return itens
        
        # Processar cada item
        for i, (descricao_elem, valor_elem) in enumerate(zip(descricoes, valores), 1):
            try:
                # Descrição do produto
                descricao = descricao_elem.get_text(strip=True) if descricao_elem else ""
                
                # Valor total do item
                valor_total = self._converter_valor(valor_elem.get_text(strip=True)) if valor_elem else 0.0
                
                # Encontrar o elemento pai (tr) para extrair outras informações
                parent_tr = descricao_elem.find_parent('tr')
                
                # Código do produto
                codigo = self._extrair_codigo_produto(parent_tr) if parent_tr else ""
                
                # Quantidade
                quantidade = self._extrair_quantidade(parent_tr) if parent_tr else 0.0
                
                # Unidade
                unidade = self._extrair_unidade(parent_tr) if parent_tr else "UN"
                
                # Valor unitário
                valor_unitario = self._extrair_valor_unitario(parent_tr) if parent_tr else 0.0
                
                item = ItemNota(
                    nota_id=0,  # Será definido pelo banco
                    descricao=descricao,
                    codigo=codigo,
                    quantidade=quantidade,
                    unidade=unidade,
                    valor_unitario=valor_unitario,
                    valor_total=valor_total,
                    ordem=i
                )
                
                itens.append(item)
                
            except Exception as e:
                logger.warning(f"Erro ao extrair item {i}: {e}")
                continue
        
        return itens
    
    def _extrair_texto_seletor(self, seletor: str) -> str:
        """Extrair texto de um seletor CSS"""
        elem = self.soup.select_one(seletor)
        return elem.get_text(strip=True) if elem else ""
    
    def _extrair_cnpj(self) -> str:
        """Extrair CNPJ do estabelecimento"""
        # Procurar por padrão de CNPJ
        cnpj_pattern = r'CNPJ:\s*(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})'
        text = self.soup.get_text()
        match = re.search(cnpj_pattern, text)
        return match.group(1) if match else ""
    
    def _extrair_endereco(self) -> str:
        """Extrair endereço do estabelecimento"""
        # Procurar por div com classe 'text' que contém endereço
        endereco_elem = self.soup.find('div', class_='text', string=re.compile(r'RUA|AV|R\.'))
        if endereco_elem:
            return endereco_elem.get_text(strip=True)
        
        # Fallback: procurar por padrão de endereço
        endereco_pattern = r'RUA [^,]+,[^,]+,[^,]+,[^,]+,[^,]+'
        text = self.soup.get_text()
        match = re.search(endereco_pattern, text)
        return match.group(0) if match else ""
    
    def _extrair_info_nota(self) -> Tuple[str, str, str]:
        """Extrair número, série e data de emissão da nota"""
        # Procurar por informações da nota
        info_pattern = r'Número:\s*(\d+)\s*Série:\s*(\d+)\s*Emissão:\s*([^-\n]+)'
        text = self.soup.get_text()
        match = re.search(info_pattern, text)
        
        if match:
            numero = match.group(1)
            serie = match.group(2)
            data_emissao = match.group(3).strip()
            return numero, serie, data_emissao
        
        return "", "", ""
    
    def _extrair_protocolo(self) -> str:
        """Extrair protocolo de autorização"""
        protocolo_pattern = r'Protocolo de Autorização:\s*(\d+)'
        text = self.soup.get_text()
        match = re.search(protocolo_pattern, text)
        return match.group(1) if match else ""
    
    def _extrair_chave_acesso(self) -> str:
        """Extrair chave de acesso"""
        # Procurar por span com classe 'chave'
        chave_elem = self.soup.find('span', class_='chave')
        if chave_elem:
            return chave_elem.get_text(strip=True).replace(" ", "")
        
        # Fallback: procurar por padrão de chave
        chave_pattern = r'(\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4}\s+\d{4})'
        text = self.soup.get_text()
        match = re.search(chave_pattern, text)
        return match.group(1).replace(" ", "") if match else ""
    
    def _extrair_valores(self) -> Tuple[float, float, float]:
        """Extrair valores da nota"""
        # Procurar por valores na seção de totais
        valor_total = 0.0
        valor_desconto = 0.0
        valor_pagar = 0.0
        
        # Valor total
        total_elem = self.soup.find('span', class_='totalNumb', string=re.compile(r'\d+,\d+'))
        if total_elem:
            valor_total = self._converter_valor(total_elem.get_text(strip=True))
        
        # Descontos
        desconto_pattern = r'Descontos R\$:\s*(\d+,\d+)'
        text = self.soup.get_text()
        match = re.search(desconto_pattern, text)
        if match:
            valor_desconto = self._converter_valor(match.group(1))
        
        # Valor a pagar
        pagar_pattern = r'Valor a pagar R\$:\s*(\d+,\d+)'
        match = re.search(pagar_pattern, text)
        if match:
            valor_pagar = self._converter_valor(match.group(1))
        
        return valor_total, valor_desconto, valor_pagar
    
    def _extrair_forma_pagamento(self) -> str:
        """Extrair forma de pagamento"""
        # Procurar por forma de pagamento
        pagamento_pattern = r'Forma de pagamento:.*?(\w+(?:\s+\w+)*)'
        text = self.soup.get_text()
        match = re.search(pagamento_pattern, text, re.DOTALL)
        return match.group(1).strip() if match else ""
    
    def _extrair_tributos(self) -> float:
        """Extrair valor dos tributos"""
        tributos_pattern = r'Tributos Totais.*?R\$\s*(\d+,\d+)'
        text = self.soup.get_text()
        match = re.search(tributos_pattern, text)
        return self._converter_valor(match.group(1)) if match else 0.0
    
    def _extrair_qtd_itens(self) -> int:
        """Extrair quantidade de itens"""
        qtd_pattern = r'Qtd\. total de itens:\s*(\d+)'
        text = self.soup.get_text()
        match = re.search(qtd_pattern, text)
        return int(match.group(1)) if match else 0
    
    def _extrair_info_tecnicas(self) -> Tuple[str, str, str]:
        """Extrair informações técnicas"""
        ambiente = "Produção"
        versao_xml = "4.00"
        versao_xslt = "2.03"
        
        # Procurar por versões no texto
        versao_pattern = r'Versão XML:\s*([\d.]+).*?Versão XSLT:\s*([\d.]+)'
        text = self.soup.get_text()
        match = re.search(versao_pattern, text)
        if match:
            versao_xml = match.group(1)
            versao_xslt = match.group(2)
        
        return ambiente, versao_xml, versao_xslt
    
    def _extrair_data_consulta(self) -> str:
        """Extrair data da consulta"""
        consulta_pattern = r'Data/Hora da Consulta:\s*(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2})'
        text = self.soup.get_text()
        match = re.search(consulta_pattern, text)
        return match.group(1) if match else ""
    
    def _extrair_codigo_produto(self, row) -> str:
        """Extrair código do produto"""
        codigo_elem = row.find('span', class_='RCod')
        if codigo_elem:
            codigo_text = codigo_elem.get_text(strip=True)
            # Extrair número do código
            codigo_match = re.search(r'(\d+)', codigo_text)
            return codigo_match.group(1) if codigo_match else ""
        return ""
    
    def _extrair_quantidade(self, row) -> float:
        """Extrair quantidade do item"""
        qtd_elem = row.find('span', class_='Rqtd')
        if qtd_elem:
            qtd_text = qtd_elem.get_text(strip=True)
            # Extrair número da quantidade
            qtd_match = re.search(r'(\d+(?:,\d+)?)', qtd_text)
            if qtd_match:
                return self._converter_valor(qtd_match.group(1))
        return 0.0
    
    def _extrair_unidade(self, row) -> str:
        """Extrair unidade do item"""
        un_elem = row.find('span', class_='RUN')
        if un_elem:
            un_text = un_elem.get_text(strip=True)
            # Extrair unidade
            un_match = re.search(r'UN:\s*(\w+)', un_text)
            return un_match.group(1) if un_match else "UN"
        return "UN"
    
    def _extrair_valor_unitario(self, row) -> float:
        """Extrair valor unitário do item"""
        vl_unit_elem = row.find('span', class_='RvlUnit')
        if vl_unit_elem:
            vl_unit_text = vl_unit_elem.get_text(strip=True)
            # Extrair valor
            vl_match = re.search(r'(\d+(?:,\d+)?)', vl_unit_text)
            if vl_match:
                return self._converter_valor(vl_match.group(1))
        return 0.0
    
    def _extrair_valor_total_item(self, row) -> float:
        """Extrair valor total do item"""
        valor_elem = row.find('span', class_='valor')
        if valor_elem:
            return self._converter_valor(valor_elem.get_text(strip=True))
        return 0.0
    
    def _converter_valor(self, valor_str: str) -> float:
        """Converter string de valor para float"""
        try:
            # Remover espaços e substituir vírgula por ponto
            valor_limpo = valor_str.replace(" ", "").replace(",", ".")
            return float(valor_limpo)
        except (ValueError, AttributeError):
            return 0.0
