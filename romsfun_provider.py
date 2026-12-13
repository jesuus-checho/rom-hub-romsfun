import re
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/?s={encoded_query}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        try:
            response = self.ctx.http.get(search_url, headers=headers)
            if response.status_code != 200:
                return []

            html_text = response.text
            results: List[SearchResult] = []
            
            pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
            matches = pattern.finditer(html_text)
            
            query_words = query.lower().split()

            for match in matches:
                href = match.group(1)
                raw_title = match.group(2)

                if not href.endswith(".html"):
                    continue

                title = re.sub(r'<[^>]+>', '', raw_title).strip()

                if not title or len(title) < 3 or title.lower() in ["download", "descargar", "read more"]:
                    continue

                # Filtro estricto
                if not all(word in title.lower() for word in query_words):
                    continue

                full_url = urljoin("https://romsfun.com", href)
                
                # --- NUEVO: Intentar extraer el enlace de 1fichier ---
                direct_url = self._extract_download_link(full_url, headers)
                
                # Si no encontramos enlace de 1fichier, usamos la página del juego como fallback
                final_url = direct_url if direct_url else full_url

                platform_detected = platform or "Unknown"
                platform_match = re.search(r'/roms/([^/]+)/', href)
                if platform_match:
                    platform_detected = platform_match.group(1).replace("-", " ").title()

                result = SearchResult(
                    source_id=final_url,
                    title=title,
                    platform=platform_detected,
                    url=final_url,
                )

                if not any(r.url == final_url for r in results):
                    results.append(result)

                if len(results) >= limit:
                    break

            return results

        except Exception:
            return []

    def _extract_download_link(self, game_url: str, headers: dict) -> Optional[str]:
        """Visita la página del juego y busca el enlace de 1fichier."""
        try:
            # La página de descarga suele ser /download/...
            # Pero a veces está en la misma página del juego. Probamos ambas.
            download_url = game_url.replace('/roms/', '/download/')
            
            response = self.ctx.http.get(download_url, headers=headers)
            if response.status_code != 200:
                # Si falla la página de descarga, probamos con la original
                response = self.ctx.http.get(game_url, headers=headers)
                if response.status_code != 200:
                    return None
            
            html = response.text
            # Buscamos cualquier enlace a 1fichier.com
            match = re.search(r'https?://(?:www\.)?1fichier\.com/\?[^"\']+', html)
            if match:
                return match.group(0)
            return None
        except Exception:
            return None
