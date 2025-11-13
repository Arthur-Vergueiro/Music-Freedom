import yt_dlp
import tkinter as tk
from tkinter import ttk
import threading
import time

class DownloaderApp:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Music Freedom")
        ##self.janela.geometry("400x250")
        
        self.criar_widgets()
        
    def criar_widgets(self):
        # URL_YouTube
        tk.Label(self.janela, text="URL do YouTube:").pack(anchor='w', padx=10, pady=(10, 0))
        self.entrada_url = tk.Entry(self.janela, width=50)
        self.entrada_url.pack(fill='x', padx=10, pady=(0, 10))
        
        # Checkbox renomear arquivo
        self.var_renomear = tk.BooleanVar(value=False)
        self.check_renomear = tk.Checkbutton(
            self.janela, 
            text="Renomear Arquivo:", 
            variable=self.var_renomear,
            command=self.toggle_renomear
        )
        self.check_renomear.pack(anchor='w', padx=10)
        
        # Campo renomear arquivo (desabilitado por padrao)
        self.entrada_nome = tk.Entry(self.janela, width=50, state='disabled', bg='#f0f0f0')
        self.entrada_nome.pack(fill='x', padx=10, pady=(0, 10))
        
        # Botao download
        self.btn = tk.Button(self.janela, text="Download Music", command=self.iniciar_download)
        self.btn.pack(pady=10)
        
        # Barra progresso
        self.progresso = ttk.Progressbar(self.janela, mode='determinate')
        self.progresso.pack(fill='x', padx=10, pady=5)
        
        # Label status
        self.lbl_status = tk.Label(self.janela, text="")
        self.lbl_status.pack()
        
        # Label para mostrar o passo atual
        self.lbl_passo = tk.Label(self.janela, text="", fg='blue')
        self.lbl_passo.pack()
    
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
                self.lbl_passo.config(text=f"Baixando: {d['filename']}")
            
            # Atualiza a barra de progresso se tiver informações de porcentagem
            if '_percent_str' in d:
                percent_str = d['_percent_str'].strip()
                if '%' in percent_str:
                    try:
                        percent = float(percent_str.replace('%', ''))
                        self.progresso['value'] = percent
                    except ValueError:
                        pass
            
        elif d['status'] == 'finished':
            self.lbl_passo.config(text="Converting MP3...")
            self.progresso['value'] = 100
    
    def iniciar_download(self):
        """Inicia o download em uma thread separada para não travar a interface"""
        thread = threading.Thread(target=self.baixar)
        thread.daemon = True
        thread.start()
    
    def baixar(self):
        """Função principal de download"""
        try:
            url = self.entrada_url.get()
            if not url:
                self.atualizar_status_temporario("Por favor, insira uma URL!", 3)
                return
            
            # Configura as opções do download
            opcoes = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': r'C:\MusicasNCS\%(artist)s - %(title)s.%(ext)s',
                'progress_hooks': [self.hook_progresso],
            }
            
            # Se o checkbox de renomear estiver marcado, usa o nome personalizado
            if self.var_renomear.get():
                nome = self.entrada_nome.get()
                if nome:
                    opcoes['outtmpl'] = f'C:\\MusicasNCS\\{nome}.%(ext)s'
            
            # Atualiza a interface
            self.btn.config(state='disabled')
            self.progresso['value'] = 0
            self.lbl_passo.config(text="Connecting to Download...")
            
            # Executa o download
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.download([url])
            
            # Download concluído com sucesso
            self.atualizar_status_temporario("Download finished!", 5)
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

# Cria e executa a aplicação
if __name__ == "__main__":
    janela = tk.Tk()
    app = DownloaderApp(janela)
    janela.mainloop()