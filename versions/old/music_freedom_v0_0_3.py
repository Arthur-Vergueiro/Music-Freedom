import yt_dlp
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys

class DownloaderApp:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Music Freedom")
        self.janela.geometry("500x350")
        
        # Pasta padrão de downloads
        self.pasta_download = r'C:\MusicasNCS'
        
        self.criar_widgets()
        
    def criar_widgets(self):
        # Frame para configurações de pasta
        frame_pasta = tk.Frame(self.janela)
        frame_pasta.pack(fill='x', padx=10, pady=10)
        
        tk.Label(frame_pasta, text="Pasta de Download:").pack(anchor='w')
        
        frame_pasta_path = tk.Frame(frame_pasta)
        frame_pasta_path.pack(fill='x', pady=5)
        
        self.entrada_pasta = tk.Entry(frame_pasta_path, width=50)
        self.entrada_pasta.insert(0, self.pasta_download)
        self.entrada_pasta.pack(side='left', fill='x', expand=True)
        
        btn_selecionar_pasta = tk.Button(
            frame_pasta_path, 
            text="📁", 
            command=self.selecionar_pasta,
            width=3
        )
        btn_selecionar_pasta.pack(side='right', padx=(5, 0))
        
        # Separador
        ttk.Separator(self.janela, orient='horizontal').pack(fill='x', padx=10, pady=5)
        
        # Frame para modo de entrada (URL ou Busca)
        frame_modo = tk.Frame(self.janela)
        frame_modo.pack(fill='x', padx=10, pady=5)
        
        self.var_modo = tk.StringVar(value="url")
        
        tk.Radiobutton(
            frame_modo, 
            text="URL do YouTube", 
            variable=self.var_modo, 
            value="url",
            command=self.mudar_modo
        ).pack(side='left')
        
        tk.Radiobutton(
            frame_modo, 
            text="Buscar Música", 
            variable=self.var_modo, 
            value="busca",
            command=self.mudar_modo
        ).pack(side='left', padx=(20, 0))
        
        # Frame para URL
        self.frame_url = tk.Frame(self.janela)
        self.frame_url.pack(fill='x', padx=10, pady=5)
        
        tk.Label(self.frame_url, text="URL do YouTube:").pack(anchor='w')
        self.entrada_url = tk.Entry(self.frame_url, width=50)
        self.entrada_url.pack(fill='x', pady=(0, 10))
        
        # Frame para Busca (inicialmente escondido)
        self.frame_busca = tk.Frame(self.janela)
        
        tk.Label(self.frame_busca, text="Buscar Música:").pack(anchor='w')
        self.entrada_busca = tk.Entry(self.frame_busca, width=50)
        self.entrada_busca.pack(fill='x', pady=(0, 10))
        
        # Checkbox para renomear arquivo
        self.var_renomear = tk.BooleanVar(value=False)
        self.check_renomear = tk.Checkbutton(
            self.janela, 
            text="Renomear Arquivo:", 
            variable=self.var_renomear,
            command=self.toggle_renomear
        )
        self.check_renomear.pack(anchor='w', padx=10, pady=5)
        
        # Campo para renomear arquivo (inicialmente desabilitado)
        self.entrada_nome = tk.Entry(self.janela, width=50, state='disabled', bg='#f0f0f0')
        self.entrada_nome.pack(fill='x', padx=10, pady=(0, 10))
        
        # Botão de download
        self.btn = tk.Button(self.janela, text="Download Music", command=self.iniciar_download, bg='#4CAF50', fg='white')
        self.btn.pack(pady=10)
        
        # Barra de progresso
        self.progresso = ttk.Progressbar(self.janela, mode='determinate')
        self.progresso.pack(fill='x', padx=10, pady=5)
        
        # Label de status
        self.lbl_status = tk.Label(self.janela, text="")
        self.lbl_status.pack()
        
        # Label para mostrar o passo atual
        self.lbl_passo = tk.Label(self.janela, text="", fg='blue')
        self.lbl_passo.pack()
    
    def mudar_modo(self):
        """Alterna entre modo URL e modo Busca"""
        if self.var_modo.get() == "url":
            self.frame_busca.pack_forget()
            self.frame_url.pack(fill='x', padx=10, pady=5)
        else:
            self.frame_url.pack_forget()
            self.frame_busca.pack(fill='x', padx=10, pady=5)
    
    def selecionar_pasta(self):
        """Abre diálogo para selecionar pasta de download"""
        pasta = filedialog.askdirectory(initialdir=self.pasta_download)
        if pasta:
            self.pasta_download = pasta
            self.entrada_pasta.delete(0, tk.END)
            self.entrada_pasta.insert(0, pasta)
    
    def toggle_renomear(self):
        """Habilita ou desabilita o campo de renomear arquivo"""
        if self.var_renomear.get():
            self.entrada_nome.config(state='normal', bg='white')
        else:
            self.entrada_nome.config(state='disabled', bg='#f0f0f0')
    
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
                self.janela.update_idletasks()
                
                url = self.buscar_e_obter_url(query)
                if not url:
                    self.atualizar_status_temporario("Nenhum resultado encontrado!", 3)
                    self.lbl_passo.config(text="")
                    return
            
            # Configura as opções do download
            opcoes = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': os.path.join(self.pasta_download, '%(title)s.%(ext)s'),
                'progress_hooks': [self.hook_progresso],
            }
            
            # Se o checkbox de renomear estiver marcado, usa o nome personalizado
            if self.var_renomear.get():
                nome = self.entrada_nome.get().strip()
                if nome:
                    opcoes['outtmpl'] = os.path.join(self.pasta_download, f'{nome}.%(ext)s')
            
            # Atualiza a interface
            self.btn.config(state='disabled')
            self.progresso['value'] = 0
            self.lbl_passo.config(text="Preparando download..." if modo == "url" else "Preparando download do resultado da busca...")
            self.janela.update_idletasks()
            
            # Executa o download
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.download([url])
            
            # Download concluído com sucesso
            self.atualizar_status_temporario("Download concluído!", 5)
            self.lbl_passo.config(text="")
            self.progresso['value'] = 0
            
        except Exception as e:
            # Em caso de erro
            self.atualizar_status_temporario(f"Erro: {str(e)}", 5)
            self.lbl_passo.config(text="")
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