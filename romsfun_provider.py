import re
import sys
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/?s={encoded_query}"
        
        # DEBUG: Avisamos de la URL exacta que vamos a visitar
        sys.stderr.write(f"[DEBUG ROMSFUN] Buscando en URL: {search_url}\n")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        }

        try:
            response = self.ctx.http.get(search_url, headers=headers, timeout=30)
            response.raise_for_status()
            html = response.text
            
            # DEBUG: Vemos cuánto HTML nos ha devuelto
            sys.stderr.write(f"[DEBUG ROMSFUN] Status: {response.status_code} - Longitud del HTML: {len(html)}\n")

            results: List[SearchResult] = []
            pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
            matches = list(pattern.finditer(html))
            
            # DEBUG: Vemos cuántos enlaces ha encontrado el regex
            sys.stderr.write(f"[DEBUG ROMSFUN] Enlaces encontrados por regex: {len(matches)}\n")

            for match in matches:
                href = match.group(1)
                raw_title = match.group(2)

                if not href.endswith(".html"):
                    continue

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
            
            # DEBUG: Cuántos resultados finales vamos a devolver
            sys.stderr.write(f"[DEBUG ROMSFUN] Resultados finales devueltos: {len(results)}\n")

            return results

        except Exception as e:
            sys.stderr.write(f"[DEBUG ROMSFUN] Error: {e}\n")
            return []
