import os
from pathlib import Path
import ctypes
from ctypes import wintypes, windll
import json

class Config:
    def __init__(self):
        self.config_file = Path("config.json")
        self.log_file = Path("metadados_debug.log")
        self.DEBUG_MODE = False  # Agora sempre visível para controle
        self.pasta_download = self.obter_pasta_musicas()
        self.carregar_configuracoes()
    
    def obter_pasta_musicas(self):
        """Obtém a pasta de Músicas padrão do sistema em qualquer idioma"""
        try:
            CSIDL_MYMUSIC = 0x0D
            SHGFP_TYPE_CURRENT = 0
            
            path = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            windll.shell32.SHGetFolderPathW(None, CSIDL_MYMUSIC, None, SHGFP_TYPE_CURRENT, path)
            
            if os.path.exists(path.value):
                return path.value
        except:
            pass
        
        try:
            music_path = os.path.join(os.path.expanduser("~"), "Music")
            if os.path.exists(music_path):
                return music_path
            
            music_path_pt = os.path.join(os.path.expanduser("~"), "Músicas")
            if os.path.exists(music_path_pt):
                return music_path_pt
        except:
            pass
        
        return os.path.join(os.path.expanduser("~"), "Music")
    
    def carregar_configuracoes(self):
        """Carrega as configurações salvas"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.pasta_download = config.get('pasta_download', self.pasta_download)
                    self.DEBUG_MODE = config.get('debug_mode', self.DEBUG_MODE)
        except:
            pass
    
    def salvar_configuracoes(self):
        """Salva as configurações atuais"""
        try:
            config = {
                'pasta_download': self.pasta_download,
                'debug_mode': self.DEBUG_MODE
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
        except:
            pass

# Constantes da interface
WINDOW_SIZE = "600x400"
WINDOW_TITLE = "Music Freedom v0.2.1"