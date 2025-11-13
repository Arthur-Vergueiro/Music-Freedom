import yt_dlp
import tkinter as tk
from tkinter import ttk, filedialog
import threading
import os
import json
from pathlib import Path
import sys

class DownloaderApp:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Music Freedom")
        self.janela.geometry("500x400")
        
        # Configurações
        self.config_file = Path("config.json")
        self.carregar_configuracoes()
        
        self.criar_widgets()
        
    def carregar_configuracoes(self):
        """Carrega as configurações salvas ou usa a pasta de Músicas do sistema"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.pasta_download = config.get('pasta_download', self.obter_pasta_musicas())
            else:
                self.pasta_download = self.obter_pasta_musicas()
        except:
            self.pasta_download = self.obter_pasta_musicas()
    
    def obter_pasta_musicas(self):
        """Obtém a pasta de Músicas padrão do sistema em qualquer idioma"""
        try:
            # Método 1: Usando o caminho conhecido do Windows
            import ctypes
            from ctypes import wintypes, windll
            
            CSIDL_MYMUSIC = 0x0D  # ID da pasta de Músicas
            SHGFP_TYPE_CURRENT = 0
            
            path = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
            windll.shell32.SHGetFolderPathW(None, CSIDL_MYMUSIC, None, SHGFP_TYPE_CURRENT, path)
            
            if os.path.exists(path.value):
                return path.value
        except:
            pass
        
        try:
            # Método 2: Usando environment variables
            music_path = os.path.join(os.path.expanduser("~"), "Music")
            if os.path.exists(music_path):
                return music_path
            
            # Tentativa para português
            music_path_pt = os.path.join(os.path.expanduser("~"), "Músicas")
            if os.path.exists(music_path_pt):
                return music_path_pt
        except:
            pass
        
        # Método 3: Fallback para pasta padrão
        return os.path.join(os.path.expanduser("~"), "Music")
    
    def salvar_configuracoes(self):
        """Salva as configurações atuais"""
        try:
            config = {
                'pasta_download': self.pasta_download
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
        except:
            pass
    
    def criar_widgets(self):
        # Frame principal para melhor organização
        main_frame = tk.Frame(self.janela)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Frame para entrada - AGORA COM DETECÇÃO AUTOMÁTICA
        frame_entrada = tk.Frame(main_frame)
        frame_entrada.pack(fill='x', pady=(0, 20))
        
        tk.Label(frame_entrada, text="Digite o nome da música ou cole a URL:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 8))
        
        self.entrada_principal = tk.Entry(frame_entrada, width=50, font=('Arial', 11))
        self.entrada_principal.pack(fill='x', pady=(0, 5))
        self.entrada_principal.bind('<Return>', lambda e: self.iniciar_download())
        
        # Label informativa sobre detecção automática
        # lbl_info = tk.Label(frame_entrada, 
        #                   text="🔍 O app detecta automaticamente se é nome ou URL", 
        #                   font=('Arial', 8), fg='gray')
        # lbl_info.pack(anchor='w')
        
        # Barra de progresso
        frame_progresso = tk.Frame(main_frame)
        frame_progresso.pack(fill='x', pady=20)
        
        self.lbl_passo = tk.Label(frame_progresso, text="Pronto para baixar", fg='green', font=('Arial', 9))
        self.lbl_passo.pack(anchor='w', pady=(0, 5))
        
        self.progresso = ttk.Progressbar(frame_progresso, mode='determinate')
        self.progresso.pack(fill='x', pady=(0, 5))
        
        self.lbl_status = tk.Label(frame_progresso, text="", font=('Arial', 9))
        self.lbl_status.pack(anchor='w')
        
        # Frame para pasta de download
        frame_pasta = tk.Frame(main_frame)
        frame_pasta.pack(fill='x', pady=10)
        
        tk.Label(frame_pasta, text="Pasta onde salvar:", font=('Arial', 9)).pack(anchor='w')
        
        frame_pasta_path = tk.Frame(frame_pasta)
        frame_pasta_path.pack(fill='x', pady=5)
        
        self.entrada_pasta = tk.Entry(frame_pasta_path, width=50, font=('Arial', 9))
        self.entrada_pasta.insert(0, self.pasta_download)
        self.entrada_pasta.pack(side='left', fill='x', expand=True)
        
        # Botões para pasta
        frame_botoes_pasta = tk.Frame(frame_pasta_path)
        frame_botoes_pasta.pack(side='right', padx=(5, 0))
        
        btn_selecionar_pasta = tk.Button(
            frame_botoes_pasta, 
            text="📁", 
            command=self.selecionar_pasta,
            width=3,
            font=('Arial', 8)
        )
        btn_selecionar_pasta.pack(side='left', padx=(2, 2))
        
        btn_abrir_pasta = tk.Button(
            frame_botoes_pasta, 
            text="📂", 
            command=self.abrir_pasta,
            width=3,
            font=('Arial', 8)
        )
        btn_abrir_pasta.pack(side='left', padx=(2, 0))
        
        # Botão de download
        self.btn = tk.Button(
            main_frame, 
            text="🎵 Download Music", 
            command=self.iniciar_download, 
            bg='#4CAF50', 
            fg='white',
            font=('Arial', 12, 'bold'),
            height=2
        )
        self.btn.pack(fill='x', pady=(20, 0))
    
    def detectar_tipo_entrada(self, texto):
        """Detecta automaticamente se o input é URL ou nome de música"""
        texto = texto.strip().lower()
        
        # Padrões que indicam URL
        padroes_url = ['http://', 'https://', 'youtube.com/', 'youtu.be/', 'www.youtube.com', 'm.youtube.com']
        
        for padrao in padroes_url:
            if padrao in texto:
                return "url"
        
        # Se não parece URL, trata como busca
        return "busca"
    
    def selecionar_pasta(self):
        """Abre diálogo para selecionar pasta de download"""
        pasta = filedialog.askdirectory(initialdir=self.pasta_download)
        if pasta:
            self.pasta_download = pasta
            self.entrada_pasta.delete(0, tk.END)
            self.entrada_pasta.insert(0, pasta)
            self.salvar_configuracoes()
    
    def abrir_pasta(self):
        """Abre a pasta de downloads no Windows Explorer"""
        try:
            pasta = self.entrada_pasta.get().strip()
            if os.path.exists(pasta):
                os.startfile(pasta)
            else:
                self.atualizar_status_temporario("Pasta não encontrada!", 3)
        except Exception as e:
            self.atualizar_status_temporario(f"Erro ao abrir pasta: {str(e)}", 3)
    
    def atualizar_status_temporario(self, mensagem, tempo=5):
        """Atualiza o status temporariamente e depois limpa"""
        self.lbl_status.config(text=mensagem)
        self.janela.after(tempo * 1000, lambda: self.lbl_status.config(text=""))
    
    def hook_progresso(self, d):
        """Hook para acompanhar o progresso do download"""
        if d['status'] == 'downloading':
            if 'filename' in d:
                nome_arquivo = os.path.basename(d['filename'])
                self.lbl_passo.config(text=f"Baixando: {nome_arquivo}")
            
            if '_percent_str' in d:
                percent_str = d['_percent_str'].strip()
                if '%' in percent_str:
                    try:
                        percent = float(percent_str.replace('%', ''))
                        self.progresso['value'] = percent
                        self.janela.update_idletasks()
                    except ValueError:
                        pass
            
        elif d['status'] == 'finished':
            self.lbl_passo.config(text="Convertendo para MP3...")
            self.progresso['value'] = 100
            self.janela.update_idletasks()
    
    def buscar_e_obter_url(self, query):
        """Busca no YouTube e retorna a URL do primeiro resultado"""
        try:
            opcoes_busca = {
                'format': 'bestaudio/best',
                'quiet': True,
                'no_warnings': True,
                'default_search': 'ytsearch',
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(opcoes_busca) as ydl:
                info = ydl.extract_info(f"ytsearch1:{query}", download=False)
                if 'entries' in info and len(info['entries']) > 0:
                    return info['entries'][0]['webpage_url']
                else:
                    return None
                    
        except Exception as e:
            print(f"Erro na busca: {e}")
            return None
    
    def obter_info_video(self, url):
        """Obtém informações do vídeo para criar nome no formato artista - música"""
        try:
            opcoes_info = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(opcoes_info) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # Tenta extrair artista e título
                titulo = info.get('title', '')
                artista = info.get('artist') or info.get('uploader', '')
                
                # Se não conseguir extrair artista do metadata, tenta do uploader
                if not artista or artista == titulo:
                    artista = info.get('uploader', 'Desconhecido')
                
                # Limpa caracteres inválidos para nome de arquivo
                def limpar_nome(texto):
                    caracteres_invalidos = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
                    for char in caracteres_invalidos:
                        texto = texto.replace(char, '')
                    return texto.strip()
                
                artista_limpo = limpar_nome(artista)
                titulo_limpo = limpar_nome(titulo)
                
                # Formato: Artista - Título
                if artista_limpo and titulo_limpo:
                    return f"{artista_limpo} - {titulo_limpo}"
                else:
                    return titulo_limpo or "musica"
                    
        except Exception as e:
            print(f"Erro ao obter informações: {e}")
            return None
    
    def iniciar_download(self):
        """Inicia o download em uma thread separada para não travar a interface"""
        thread = threading.Thread(target=self.baixar)
        thread.daemon = True
        thread.start()
    
    def baixar(self):
        """Função principal de download com detecção automática"""
        try:
            # Atualiza a pasta de download
            self.pasta_download = self.entrada_pasta.get().strip()
            if not self.pasta_download:
                self.atualizar_status_temporario("Selecione uma pasta de download!", 3)
                return
            
            # Salva a pasta selecionada
            self.salvar_configuracoes()
            
            # Cria a pasta se não existir
            if not os.path.exists(self.pasta_download):
                os.makedirs(self.pasta_download)
            
            # Obtém e processa o input do usuário
            input_usuario = self.entrada_principal.get().strip()
            if not input_usuario:
                self.atualizar_status_temporario("Por favor, digite algo para baixar!", 3)
                return
            
            # DETECÇÃO AUTOMÁTICA do tipo de entrada
            tipo_entrada = self.detectar_tipo_entrada(input_usuario)
            url = ""
            
            if tipo_entrada == "url":
                url = input_usuario
                self.lbl_passo.config(text="Processando URL...")
                self.lbl_status.config(text="Detectado: URL do YouTube")
            else:
                self.lbl_passo.config(text="Buscando música...")
                self.lbl_status.config(text=f"Buscando: '{input_usuario}'")
                self.janela.update_idletasks()
                
                url = self.buscar_e_obter_url(input_usuario)
                if not url:
                    self.atualizar_status_temporario("Nenhum resultado encontrado!", 3)
                    self.lbl_passo.config(text="Pronto para baixar")
                    self.lbl_status.config(text="")
                    return
            
            # Obtém informações para o nome do arquivo
            self.lbl_passo.config(text="Obtendo informações da música...")
            self.janela.update_idletasks()
            
            nome_arquivo = self.obter_info_video(url)
            if not nome_arquivo:
                nome_arquivo = "musica"
            
            # Configura as opções do download
            opcoes = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': os.path.join(self.pasta_download, nome_arquivo + '.%(ext)s'),
                'progress_hooks': [self.hook_progresso],
            }
            
            # Atualiza a interface
            self.btn.config(state='disabled')
            self.progresso['value'] = 0
            self.lbl_passo.config(text="Iniciando download...")
            self.janela.update_idletasks()
            
            # Executa o download
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.download([url])
            
            # Download concluído com sucesso
            self.atualizar_status_temporario("Download concluído com sucesso! 🎵", 5)
            self.lbl_passo.config(text="Pronto para baixar")
            self.lbl_status.config(text="")
            self.progresso['value'] = 0
            
            # Limpa o campo de entrada
            self.entrada_principal.delete(0, tk.END)
            
        except Exception as e:
            # Em caso de erro
            self.atualizar_status_temporario(f"Erro: {str(e)}", 5)
            self.lbl_passo.config(text="Erro no download")
            self.progresso['value'] = 0
        
        finally:
            # Reabilita o botão independente do resultado
            self.btn.config(state='normal')
            self.janela.update_idletasks()

# Cria e executa a aplicação
if __name__ == "__main__":
    janela = tk.Tk()
    app = DownloaderApp(janela)
    janela.mainloop()