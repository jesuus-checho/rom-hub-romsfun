import re
import html
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/?s={encoded_query}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        }

        try:
            response = self.ctx.http.get(search_url, headers=headers)
            if response.status_code != 200:
                return []

            html_text = response.text
            results: List[SearchResult] = []
            
            # Buscamos el título y la URL
            pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
            matches = pattern.finditer(html_text)
            
            # Convertimos la búsqueda a minúsculas para comparar
            query_words = query.lower().split()

            for match in matches:
                href = match.group(1)
                raw_title = match.group(2)

                if not href.endswith(".html"):
                    continue

                # Limpiamos etiquetas HTML y decodificamos entidades (como &amp;)
                title = re.sub(r'<[^>]+>', '', raw_title).strip()
                title = html.unescape(title)

                if not title or len(title) < 3 or title.lower() in ["download", "descargar", "read more"]:
                    continue

                # FILTRO ANTI-INTRUSOS: El título debe contener al menos una palabra de lo que buscamos
                if not any(word in title.lower() for word in query_words):
                    continue

                # Extraemos la plataforma real de la URL (ej: playstation-4)
                platform_detected = platform or "Unknown"
                platform_match = re.search(r'/roms/([^/]+)/', href)
                if platform_match:
                    platform_detected = platform_match.group(1).replace("-", " ").title()

                full_url = urljoin("https://romsfun.com", href)

                result = SearchResult(
                    source_id=full_url,
                    title=title,
                    platform=platform_detected,
                    url=full_url,
                )

                # Evitamos duplicados
                if not any(r.url == full_url for r in results):
                    results.append(result)

                if len(results) >= limit:
                    break

            return results

        except Exception:
            return []
