import re
import sys
import traceback
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        log_path = "/config/rom-hub/plugins/romsfun/debug.log"
        
        def log(msg):
            with open(log_path, "a") as f:
                f.write(str(msg) + "\n")

        # Limpiamos el log anterior
        with open(log_path, "w") as f:
            f.write(f"--- Busqueda: {query} | Plataforma: {platform} ---\n")

        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/?s={encoded_query}"
        log(f"URL: {search_url}")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }

        try:
            log("Haciendo peticion con self.ctx.http...")
            response = self.ctx.http.get(search_url, headers=headers, timeout=30)
            html = response.text
            log(f"Status: {response.status_code} | Longitud HTML: {len(html)}")

            results: List[SearchResult] = []
            pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
            matches = list(pattern.finditer(html))
            log(f"Enlaces encontrados por regex: {len(matches)}")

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
            
            log(f"Resultados finales devueltos: {len(results)}")
            if len(results) == 0:
                log(f"Fragmento del HTML recibido: {html[:200]}")
                
            return results

        except Exception as e:
            log(f"EXCEPCION: {e}")
            log(traceback.format_exc())
            return []
