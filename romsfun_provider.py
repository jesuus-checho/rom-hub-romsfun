import re
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/search/?q={encoded_query}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        }

        try:
            response = self.ctx.http.get(search_url, headers=headers, timeout=30)
            response.raise_for_status()
            html = response.text

            results: List[SearchResult] = []
            
            # Usamos expresiones regulares para buscar enlaces de juegos sin necesidad de bs4
            # Busca etiquetas <a> que contengan /roms/ o /game/ en el href
            pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
            matches = pattern.finditer(html)

            for match in matches:
                href = match.group(1)
                raw_title = match.group(2)
                
                # Limpiamos las etiquetas HTML que pueda haber dentro del título
                title = re.sub(r'<[^>]+>', '', raw_title).strip()
                
                if not title or len(title) < 3 or title.lower() in ["download", "descargar", "read more"]:
                    continue

                full_url = urljoin("https://romsfun.com", href)
                
                result = SearchResult(
                    source_id=full_url,
                    title=title,
                    platform=platform or "Unknown",
                    url=full_url,
                )
                
                if not any(r.url == full_url for r in results):
                    results.append(result)
                    
                if len(results) >= limit:
                    break

            print(f"[romsfun-plugin] Búsqueda de '{query}' devolvió {len(results)} resultados.")
            return results

        except Exception as e:
            print(f"[romsfun-plugin] Error: {e}")
            return []
