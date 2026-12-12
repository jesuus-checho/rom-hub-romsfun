import re
import traceback
from typing import List, Optional
from urllib.parse import urljoin, quote_plus
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: Optional[str], limit: int) -> List[SearchResult]:
        encoded_query = quote_plus(query)
        search_url = f"https://romsfun.com/?s={encoded_query}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        }

        # OJO: Hemos quitado el try/except general. 
        # Si algo falla, Romarr mostrará el error exacto en la interfaz.
        
        response = self.ctx.http.get(search_url, headers=headers)
        
        if response.status_code != 200:
            raise Exception(f"RomsFun devolvió un error HTTP {response.status_code}")

        html_text = response.text
        results: List[SearchResult] = []
        
        pattern = re.compile(r'<a\s+[^>]*href="([^"]*(?:/roms/|/game/)[^"]*)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
        matches = list(pattern.finditer(html_text))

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

            if not all(word in title.lower() for word in query_words):
                continue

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

            if not any(r.url == full_url for r in results):
                results.append(result)

            if len(results) >= limit:
                break

        return results
