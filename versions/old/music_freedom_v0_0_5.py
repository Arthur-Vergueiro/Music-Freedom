import yt_dlp
import tkinter as tk
from tkinter import ttk, filedialog
import threading
import os
import json
from pathlib import Path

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
        """Carrega as configurações salvas ou usa padrões"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.pasta_download = config.get('pasta_download', r'C:\MusicasNCS')
            else:
                self.pasta_download = r'C:\MusicasNCS'
        except:
            self.pasta_download = r'C:\MusicasNCS'
    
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
        # Frame para modo de entrada (Busca ou URL) - NO TOPO
        frame_modo = tk.Frame(self.janela)
        frame_modo.pack(fill='x', padx=20, pady=(20, 10))
        
        self.var_modo = tk.StringVar(value="busca")  # BUSCA POR PADRÃO
        
        tk.Radiobutton(
            frame_modo, 
            text="Buscar Música", 
            variable=self.var_modo, 
            value="busca",
            command=self.mudar_modo,
            font=('Arial', 10, 'bold')
        ).pack(side='left')
        
        tk.Radiobutton(
            frame_modo, 
            text="URL do YouTube", 
            variable=self.var_modo, 
            value="url",
            command=self.mudar_modo,
            font=('Arial', 10)
        ).pack(side='left', padx=(20, 0))
        
        # FRAME CONTAINER para os campos de entrada - MESMA POSIÇÃO SEMPRE
        self.frame_campos = tk.Frame(self.janela)
        self.frame_campos.pack(fill='x', padx=20, pady=5)
        
        # Frame para Busca (VISÍVEL por padrão)
        self.frame_busca = tk.Frame(self.frame_campos)
        self.frame_busca.pack(fill='x')
        
        tk.Label(self.frame_busca, text="Digite o nome da música ou artista:", font=('Arial', 9)).pack(anchor='w')
        self.entrada_busca = tk.Entry(self.frame_busca, width=50, font=('Arial', 10))
        self.entrada_busca.pack(fill='x', pady=(5, 0))
        self.entrada_busca.bind('<Return>', lambda e: self.iniciar_download())
        
        # Frame para URL (INVISÍVEL por padrão)
        self.frame_url = tk.Frame(self.frame_campos)
        
        tk.Label(self.frame_url, text="Cole a URL do YouTube:", font=('Arial', 9)).pack(anchor='w')
        self.entrada_url = tk.Entry(self.frame_url, width=50, font=('Arial', 10))
        self.entrada_url.pack(fill='x', pady=(5, 0))
        self.entrada_url.bind('<Return>', lambda e: self.iniciar_download())
        
        # Barra de progresso
        frame_progresso = tk.Frame(self.janela)
        frame_progresso.pack(fill='x', padx=20, pady=20)
        
        self.lbl_passo = tk.Label(frame_progresso, text="Pronto para baixar", fg='green', font=('Arial', 9))
        self.lbl_passo.pack(anchor='w', pady=(0, 5))
        
        self.progresso = ttk.Progressbar(frame_progresso, mode='determinate')
        self.progresso.pack(fill='x', pady=(0, 5))
        
        self.lbl_status = tk.Label(frame_progresso, text="", font=('Arial', 9))
        self.lbl_status.pack(anchor='w')
        
        # Frame para pasta de download
        frame_pasta = tk.Frame(self.janela)
        frame_pasta.pack(fill='x', padx=20, pady=10)
        
        tk.Label(frame_pasta, text="Pasta onde salvar:", font=('Arial', 9)).pack(anchor='w')
        
        frame_pasta_path = tk.Frame(frame_pasta)
        frame_pasta_path.pack(fill='x', pady=5)
        
        self.entrada_pasta = tk.Entry(frame_pasta_path, width=50, font=('Arial', 9))
        self.entrada_pasta.insert(0, self.pasta_download)
        self.entrada_pasta.pack(side='left', fill='x', expand=True)
        
        btn_selecionar_pasta = tk.Button(
            frame_pasta_path, 
            text="📁", 
            command=self.selecionar_pasta,
            width=3,
            font=('Arial', 8)
        )
        btn_selecionar_pasta.pack(side='right', padx=(5, 0))
        
        # Botão de download
        self.btn = tk.Button(
            self.janela, 
            text="🎵 Download Music", 
            command=self.iniciar_download, 
            bg='#4CAF50', 
            fg='white',
            font=('Arial', 11, 'bold'),
            height=2
        )
        self.btn.pack(fill='x', padx=20, pady=20)
    
    def mudar_modo(self):
        """Alterna entre modo Busca e modo URL - AGORA MANTÉM A POSIÇÃO"""
        if self.var_modo.get() == "url":
            self.frame_busca.pack_forget()  # Esconde busca
            self.frame_url.pack(fill='x')   # Mostra URL NO MESMO LUGAR
            self.entrada_url.focus()
        else:
            self.frame_url.pack_forget()    # Esconde URL
            self.frame_busca.pack(fill='x') # Mostra busca NO MESMO LUGAR
            self.entrada_busca.focus()
    
    def selecionar_pasta(self):
        """Abre diálogo para selecionar pasta de download"""
        pasta = filedialog.askdirectory(initialdir=self.pasta_download)
        if pasta:
            self.pasta_download = pasta
            self.entrada_pasta.delete(0, tk.END)
            self.entrada_pasta.insert(0, pasta)
            self.salvar_configuracoes()  # SALVA A PASTA SELECIONADA
    
    def atualizar_status_temporario(self, mensagem, tempo=5):
        """Atualiza o status temporariamente e depois limpa"""
        self.lbl_status.config(text=mensagem)
        # Agenda a limpeza da mensagem após o tempo especificado
        self.janela.after(tempo * 1000, lambda: self.lbl_status.config(text=""))
    
    def hook_progresso(self, d):
        """Hook para acompanhar o progresso do download"""
        if d['status'] == 'downloading':
            # Atualiza o passo atual
            if 'filename' in d:
                nome_arquivo = os.path.basename(d['filename'])
                self.lbl_passo.config(text=f"Baixando: {nome_arquivo}")
            
            # Atualiza a barra de progresso se tiver informações de porcentagem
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
        """Função principal de download"""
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
            
            url = ""
            modo = self.var_modo.get()
            
            if modo == "url":
                url = self.entrada_url.get().strip()
                if not url:
                    self.atualizar_status_temporario("Por favor, insira uma URL!", 3)
                    return
            else:
                query = self.entrada_busca.get().strip()
                if not query:
                    self.atualizar_status_temporario("Por favor, digite o que buscar!", 3)
                    return
                
                self.lbl_passo.config(text="Buscando música...")
                self.lbl_status.config(text=f"Buscando: '{query}'")
                self.janela.update_idletasks()
                
                url = self.buscar_e_obter_url(query)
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
            self.lbl_passo.config(text="Iniciando download..." if modo == "url" else "Baixando resultado da busca...")
            self.janela.update_idletasks()
            
            # Executa o download
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.download([url])
            
            # Download concluído com sucesso
            self.atualizar_status_temporario("Download concluído com sucesso! 🎵", 5)
            self.lbl_passo.config(text="Pronto para baixar")
            self.lbl_status.config(text="")
            self.progresso['value'] = 0
            
            # Limpa os campos de entrada
            if modo == "busca":
                self.entrada_busca.delete(0, tk.END)
            else:
                self.entrada_url.delete(0, tk.END)
            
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