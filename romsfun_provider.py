import re
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult
from bs4 import BeautifulSoup

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        # URL correcta de búsqueda en RomsFun
        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/search/?q={encoded_query}"

        # Simulamos un navegador para que no nos bloqueen
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        }

        try:
            # Hacemos la petición
            response = self.ctx.http.get(search_url, headers=headers, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            results: List[SearchResult] = []
            
            # Buscamos enlaces que lleven a juegos. 
            # En RomsFun, los enlaces a juegos suelen contener "/roms/" o "/game/"
            for item in soup.find_all("a", href=True):
                href = item.get("href")
                
                # Filtramos para quedarnos solo con los enlaces a juegos
                if "/roms/" in href or "/game/" in href:
                    title = item.get_text(strip=True)
                    
                    # Evitamos enlaces vacíos o botones genéricos
                    if not title or len(title) < 3 or title.lower() in ["download", "descargar"]:
                        continue

                    full_url = urljoin("https://romsfun.com", href)
                    
                    result = SearchResult(
                        source_id=full_url,
                        title=title,
                        platform=platform or "Unknown",
                        url=full_url,
                    )
                    
                    # Evitamos duplicados
                    if not any(r.url == full_url for r in results):
                        results.append(result)
                        
                    if len(results) >= limit:
                        break

            print(f"[romsfun-plugin] Búsqueda de '{query}' devolvió {len(results)} resultados.")
            return results

        except Exception as e:
            print(f"[romsfun-plugin] Error: {e}")
            return []
