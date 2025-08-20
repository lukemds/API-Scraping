from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class AdvancedScraper:
    def __init__(self, headless: bool = True):
        """
        Inicializar o scraper avançado com Selenium
        
        Args:
            headless: Se True, executa o navegador em modo headless
        """
        self.headless = headless
        self.driver = None
        
    def setup_driver(self):
        """Configurar o driver do Chrome"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            logger.info("Driver do Chrome configurado com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao configurar driver: {e}")
            raise
    
    def scrape_with_selenium(self, url: str, selectors: Optional[Dict[str, str]] = None, 
                           wait_time: int = 5, wait_for_element: Optional[str] = None) -> Dict[str, Any]:
        """
        Realizar scraping usando Selenium
        
        Args:
            url: URL para fazer scraping
            selectors: Dicionário com seletores CSS
            wait_time: Tempo de espera em segundos
            wait_for_element: Seletor CSS para aguardar carregamento
            
        Returns:
            Dicionário com dados extraídos
        """
        if not self.driver:
            self.setup_driver()
        
        try:
            logger.info(f"Iniciando scraping com Selenium: {url}")
            
            # Navegar para a URL
            self.driver.get(url)
            
            # Aguardar carregamento da página
            if wait_for_element:
                WebDriverWait(self.driver, wait_time).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, wait_for_element))
                )
            else:
                time.sleep(wait_time)
            
            # Obter o HTML da página
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Extrair dados
            scraped_data = {}
            
            if selectors:
                for key, selector in selectors.items():
                    try:
                        elements = soup.select(selector)
                        if elements:
                            if len(elements) == 1:
                                scraped_data[key] = elements[0].get_text(strip=True)
                            else:
                                scraped_data[key] = [elem.get_text(strip=True) for elem in elements]
                        else:
                            scraped_data[key] = None
                    except Exception as e:
                        logger.warning(f"Erro ao extrair {key}: {e}")
                        scraped_data[key] = None
            else:
                # Extrair informações básicas
                scraped_data = {
                    "title": soup.title.string if soup.title else None,
                    "meta_description": soup.find("meta", {"name": "description"})["content"] if soup.find("meta", {"name": "description"}) else None,
                    "headings": [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"])],
                    "links": [a.get("href") for a in soup.find_all("a", href=True)][:10],
                    "text_content": soup.get_text()[:500] + "..." if len(soup.get_text()) > 500 else soup.get_text()
                }
            
            logger.info(f"Scraping com Selenium concluído: {url}")
            return scraped_data
            
        except Exception as e:
            logger.error(f"Erro no scraping com Selenium: {e}")
            raise
    
    def take_screenshot(self, filename: str = "screenshot.png"):
        """Tirar screenshot da página atual"""
        if self.driver:
            self.driver.save_screenshot(filename)
            logger.info(f"Screenshot salvo: {filename}")
    
    def close(self):
        """Fechar o driver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            logger.info("Driver fechado")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
