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
            f.write(f"--- Busqueda: {query} | Plataforma: {platform} | Limit: {limit} ---\n")

        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/?s={encoded_query}"
        log(f"URL: {search_url}")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }

        try:
            log("Iniciando peticion HTTP...")
            response = self.ctx.http.get(search_url, headers=headers)
            log(f"Status code: {response.status_code}")
            
            if response.status_code != 200:
                log(f"Error HTTP, abortando. Codigo: {response.status_code}")
                return []

            html_text = response.text
            log(f"HTML recibido. Longitud: {len(html_text)} bytes")

            results: List[SearchResult] = []
            pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
            matches = list(pattern.finditer(html_text))
            log(f"Enlaces encontrados por regex: {len(matches)}")

            query_words = query.lower().split()

            for match in matches:
                href = match.group(1)
                raw_title = match.group(2)

                if not href.endswith(".html"):
                    continue

                title = re.sub(r'<[^>]+>', '', raw_title).strip()
                import html as html_lib
                title = html_lib.unescape(title)

                if not title or len(title) < 3:
                    continue

                # Filtro: todas las palabras deben estar
                if not all(word in title.lower() for word in query_words):
                    continue

                platform_detected = platform or "Unknown"
                platform_match = re.search(r'/roms/([^/]+)/', href)
                if platform_match:
                    # Mapeamos la URL a un formato estándar
                    plat_raw = platform_match.group(1).replace("-", " ").title()
                    # Romarr a veces espera nombres exactos. Si busca PS4, que ponga PS4.
                    platform_detected = plat_raw

                full_url = urljoin("https://romsfun.com", href)

                result = SearchResult(
                    source_id=full_url,
                    title=title,
                    platform=platform_detected,
                    url=full_url,
                )

                if not any(r.url == full_url for r in results):
                    results.append(result)

                if len(results) >= limit:
                    break

            log(f"Resultados finales devueltos a Romarr: {len(results)}")
            return results

        except Exception as e:
            log(f"EXCEPCION: {e}")
            log(traceback.format_exc())
            return []
