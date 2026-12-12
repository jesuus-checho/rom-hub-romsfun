import sys
from rom_hub_sdk import SearchProvider, SearchResult

class Search(SearchProvider):
    def search(self, query: str, platform: str, limit: int):
        # Escribimos en los logs del contenedor para ver qué pasa
        print(f"[ROMSFUN DEBUG] 1. Búsqueda iniciada. Query: {query} | Platform: {platform}", file=sys.stderr)
        
        url = f"https://romsfun.com/?s={query.replace(' ', '+')}"
        print(f"[ROMSFUN DEBUG] 2. Llamando a la URL: {url}", file=sys.stderr)
        
        try:
            # Hacemos la petición sin headers personalizados por si el SDK se queja
            response = self.ctx.http.get(url)
            print(f"[ROMSFUN DEBUG] 3. Status Code: {response.status_code}", file=sys.stderr)
            
            html = response.text
            print(f"[ROMSFUN DEBUG] 4. Longitud del HTML recibido: {len(html)}", file=sys.stderr)
            
            # Devolvemos un resultado falso para comprobar si Romarr lo acepta
            print(f"[ROMSFUN DEBUG] 5. Devolviendo 1 resultado de prueba.", file=sys.stderr)
            return [
                SearchResult(
                    source_id="123",
                    title=f"PRUEBA {query}",
                    platform="PS4",
                    url="https://romsfun.com/test.html"
                )
            ]
        except Exception as e:
            print(f"[ROMSFUN DEBUG] ERROR FATAL: {e}", file=sys.stderr)
            return []
