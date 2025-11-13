import yt_dlp
import threading
import os
from utils import Utils

class Downloader:
    def __init__(self, config, metadata_searcher):
        self.config = config
        self.metadata_searcher = metadata_searcher
        self.utils = Utils()
        self.resultados_disponiveis = []
    
    def detectar_tipo_entrada(self, texto):
        """Detecta automaticamente se o input é URL ou nome de música"""
        texto = texto.strip().lower()
        
        # Padrões que indicam URL
        padroes_url = [
            'http://', 'https://', 'youtube.com/watch', 'youtu.be/', 
            'www.youtube.com', 'm.youtube.com'
        ]
        
        for padrao in padroes_url:
            if padrao in texto:
                return "url"
        
        return "busca"

    def buscar_resultados_youtube(self, query, limite=10):
        """Busca resultados no YouTube e retorna lista detalhada"""
        try:
            opcoes_busca = {
                'format': 'bestaudio/best',
                'quiet': True,
                'no_warnings': True,
                'default_search': f'ytsearch{limite}',
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(opcoes_busca) as ydl:
                info = ydl.extract_info(f"ytsearch{limite}:{query}", download=False)
                
                resultados = []
                for i, entry in enumerate(info.get('entries', [])):
                    if entry:
                        pontuacao = self.calcular_pontuacao_resultado(entry, query)
                        
                        resultado = {
                            'indice': i + 1,
                            'titulo': entry.get('title', ''),
                            'canal': entry.get('uploader', ''),
                            'url': entry.get('webpage_url', ''),
                            'duracao': self.utils.formatar_duracao(entry.get('duration', 0)),
                            'visualizacoes': f"{entry.get('view_count', 0):,}",
                            'pontuacao': pontuacao,
                        }
                        resultados.append(resultado)
                
                # Ordena por pontuação
                resultados.sort(key=lambda x: x['pontuacao'], reverse=True)
                
                # Log dos resultados
                self.utils.log_metadados(
                    self.config.log_file,
                    f"Busca YouTube: {query}", 
                    resultados, 
                    self.config.DEBUG_MODE
                )
                
                return resultados
                    
        except Exception as e:
            print(f"Erro na busca: {e}")
            return []
    
    def calcular_pontuacao_resultado(self, entry, query_original):
        """Calcula pontuação inteligente para os resultados"""
        titulo = entry.get('title', '').lower()
        canal = entry.get('uploader', '').lower()
        duracao = entry.get('duration', 0)
        
        pontuacao = 0
        
        # Penaliza padrões indesejados
        padroes_indesejados = [
            'ao vivo', 'live', 'letra', 'demo', 'cover', 
            'remaster', 'lyric video', 'acústico', 'acoustic'
        ]
        
        for padrao in padroes_indesejados:
            if padrao in titulo:
                pontuacao -= 10
        
        # Bonus por palavras da query
        palavras_query = query_original.lower().split()
        for palavra in palavras_query:
            if palavra in titulo:
                pontuacao += 5
            if palavra in canal:
                pontuacao += 3
        
        # Bonus por "audio" no título
        if 'audio' in titulo:
            pontuacao += 3
        
        # Bonus por duração razoável (2-10 minutos)
        if 120 <= duracao <= 600:
            pontuacao += 5
        elif duracao > 600:
            pontuacao -= 5
        
        # Bonus por views (popularidade)
        views = entry.get('view_count', 0)
        if views > 100000:
            pontuacao += 3
        
        return pontuacao
    
    def detectar_tipo_entrada(self, texto):
        """Detecta automaticamente se o input é URL ou nome de música"""
        texto = texto.strip().lower()
        
        padroes_url = [
            'http://', 'https://', 'youtube.com/', 'youtu.be/', 
            'www.youtube.com', 'm.youtube.com'
        ]
        
        for padrao in padroes_url:
            if padrao in texto:
                return "url"
        
        return "busca"