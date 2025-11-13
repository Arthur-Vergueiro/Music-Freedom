import re
import os
from datetime import datetime
from pathlib import Path

class Utils:
    @staticmethod
    def limpar_nome_musica(texto):
        """Limpa e extrai informações do nome da música"""
        # Remove caracteres especiais mas mantém acentos
        texto = re.sub(r'[^\w\sàáâãèéêìíîòóôõùúûçÀÁÂÃÈÉÊÌÍÎÒÓÔÕÙÚÛÇ\-&]', '', texto)
        
        # Padrões para remover (versões indesejadas)
        padroes_remover = [
            r'\(?ao\s+vivo\)?', r'\(?live\)?', r'\(?demo\)?',
            r'\(?cover\)?', r'\(?lyric\s+video\)?', r'\(?letra\)?'
        ]
        
        for padrao in padroes_remover:
            texto = re.sub(padrao, '', texto, flags=re.IGNORECASE)
        
        # Remove espaços extras
        texto = re.sub(r'\s+', ' ', texto).strip()
        
        return texto
    
    @staticmethod
    def formatar_duracao(segundos):
        """Formata duração de segundos para MM:SS"""
        if not segundos:
            return "N/A"
        minutos = segundos // 60
        segundos = segundos % 60
        return f"{minutos:02d}:{segundos:02d}"
    
    @staticmethod
    def log_metadados(log_file, titulo, dados, debug_mode=True):
        """Registra os metadados encontrados em um arquivo de log"""
        if not debug_mode:
            return
            
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*60}\n")
                f.write(f"TIMESTAMP: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"BUSCA: {titulo}\n")
                f.write(f"{'='*60}\n")
                
                if isinstance(dados, dict):
                    for key, value in dados.items():
                        f.write(f"{key}: {value}\n")
                elif isinstance(dados, list):
                    for i, item in enumerate(dados):
                        f.write(f"\n--- RESULTADO {i+1} ---\n")
                        if isinstance(item, dict):
                            for k, v in item.items():
                                f.write(f"  {k}: {v}\n")
                        else:
                            f.write(f"  {item}\n")
                else:
                    f.write(f"DADOS: {dados}\n")
                
                f.write(f"{'='*60}\n\n")
        except Exception as e:
            print(f"Erro ao escrever log: {e}")
    
    @staticmethod
    def extrair_artista_titulo_do_query(query):
        """Tenta extrair artista e título da query de busca"""
        # Padrões comuns: "Artista - Música", "Artista: Música", etc.
        padroes = [
            r'(.+?)\s*[-–—]\s*(.+)',  # Artista - Música
            r'(.+?)\s*[:\|]\s*(.+)',   # Artista: Música
        ]
        
        for padrao in padroes:
            match = re.match(padrao, query, re.IGNORECASE)
            if match:
                artista = match.group(1).strip()
                titulo = match.group(2).strip()
                return artista, titulo
        
        return None, query
    
    @staticmethod
    def limpar_nome_arquivo(texto):
        """Remove caracteres inválidos para nome de arquivo"""
        if not texto:
            return texto
        caracteres_invalidos = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in caracteres_invalidos:
            texto = texto.replace(char, '')
        return texto.strip()