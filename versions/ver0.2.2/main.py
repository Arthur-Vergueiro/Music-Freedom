import tkinter as tk
from config import Config
from utils import Utils
from metadata import MetadataSearcher
from downloader import Downloader
from interface import Interface

def main():
    # Inicializa configurações
    config = Config()
    
    # Inicializa utilitários
    utils = Utils()
    
    # Inicializa buscador de metadados
    metadata_searcher = MetadataSearcher(config)
    
    # Inicializa downloader
    downloader = Downloader(config, metadata_searcher)
    
    # Cria janela principal
    janela = tk.Tk()
    
    # Inicializa interface
    app = Interface(janela, config, downloader, metadata_searcher)
    
    # Inicia loop principal
    janela.mainloop()

if __name__ == "__main__":
    main()