import requests
from utils import Utils

class MetadataSearcher:
    def __init__(self, config):
        self.config = config
        self.utils = Utils()
    
    def buscar_metadados_externos(self, artista, titulo):
        """Busca metadados precisos em APIs externas de música"""
        try:
            # API do MusicBrainz
            musicbrainz_url = "https://musicbrainz.org/ws/2/recording/"
            params = {
                'query': f'artist:"{artista}" AND recording:"{titulo}"',
                'fmt': 'json',
                'limit': 5
            }
            
            response = requests.get(musicbrainz_url, params=params, timeout=10)
            musicbrainz_results = []
            
            if response.status_code == 200:
                data = response.json()
                recordings = data.get('recordings', [])
                
                for i, recording in enumerate(recordings):
                    artista_correto = recording.get('artist-credit', [{}])[0].get('name', artista)
                    titulo_correto = recording.get('title', titulo)
                    
                    # Informações do release (álbum)
                    album_info = None
                    ano = None
                    track_number = None
                    
                    if recording.get('releases'):
                        release = recording['releases'][0]
                        album_info = release.get('title')
                        if release.get('date'):
                            ano = release['date'][:4]
                        
                        for medium in release.get('media', []):
                            for track in medium.get('tracks', []):
                                if track.get('title', '').lower() == titulo.lower():
                                    track_number = track.get('position')
                                    break
                    
                    result = {
                        'fonte': 'MusicBrainz',
                        'posicao': i + 1,
                        'artista': artista_correto,
                        'titulo': titulo_correto,
                        'album': album_info,
                        'ano': ano,
                        'track_number': track_number,
                        'score': recording.get('score', 0)
                    }
                    musicbrainz_results.append(result)
            
            # Log dos resultados
            self.utils.log_metadados(
                self.config.log_file, 
                f"MusicBrainz: {artista} - {titulo}", 
                musicbrainz_results, 
                self.config.DEBUG_MODE
            )
            
            if musicbrainz_results:
                melhor_resultado = max(musicbrainz_results, key=lambda x: x.get('score', 0))
                melhor_resultado['todos_resultados'] = musicbrainz_results
                return melhor_resultado
            
            return None
            
        except Exception as e:
            print(f"Erro ao buscar metadados externos: {e}")
            self.utils.log_metadados(
                self.config.log_file,
                f"ERRO MusicBrainz: {artista} - {titulo}", 
                str(e), 
                self.config.DEBUG_MODE
            )
            return None