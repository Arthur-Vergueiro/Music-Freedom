import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
from config import WINDOW_SIZE, WINDOW_TITLE
import threading
from utils import Utils
import os
import yt_dlp
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, TIT2, TPE1, TALB, TYER, TRCK, TCON

class Interface:
    def __init__(self, janela, config, downloader, metadata_searcher):
        self.janela = janela
        self.config = config
        self.downloader = downloader
        self.metadata_searcher = metadata_searcher
        self.utils = Utils()
        
        self.janela.title(WINDOW_TITLE)
        self.janela.geometry(WINDOW_SIZE)
        
        self.resultados_disponiveis = []
        self.criar_widgets()
    
    def criar_widgets(self):
        """Cria todos os widgets da interface"""
        # Frame principal
        main_frame = tk.Frame(self.janela)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Frame para controles superiores (debug e busca detalhada)
        frame_controles = tk.Frame(main_frame)
        frame_controles.pack(fill='x', pady=(0, 10))
        
        # Checkbox para modo debug (SEMPRE VISÍVEL agora)
        self.var_debug = tk.BooleanVar(value=self.config.DEBUG_MODE)
        chk_debug = tk.Checkbutton(
            frame_controles, 
            text="Modo Debug", 
            variable=self.var_debug,
            command=self.toggle_debug_mode,
            font=('Arial', 9)
        )
        chk_debug.pack(side='left', padx=(0, 15))
        
        # Checkbox para busca detalhada
        self.var_busca_detalhada = tk.BooleanVar(value=False)
        chk_busca_detalhada = tk.Checkbutton(
            frame_controles, 
            text="Busca Detalhada", 
            variable=self.var_busca_detalhada,
            command=self.toggle_busca_detalhada,
            font=('Arial', 9)
        )
        chk_busca_detalhada.pack(side='left')
        
        # FRAME CONTAINER para os campos de entrada - POSIÇÃO FIXA
        self.frame_campos_container = tk.Frame(main_frame)
        self.frame_campos_container.pack(fill='x', pady=(0, 15))
        
        # Frame para busca rápida (padrão) - DENTRO DO CONTAINER
        self.frame_busca_rapida = tk.Frame(self.frame_campos_container)
        self.frame_busca_rapida.pack(fill='x')
        
        tk.Label(self.frame_busca_rapida, text="Digite o nome da música ou cole a URL:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 8))
        
        self.entrada_principal = tk.Entry(self.frame_busca_rapida, width=60, font=('Arial', 11))
        self.entrada_principal.pack(fill='x', pady=(0, 5))
        self.entrada_principal.bind('<Return>', lambda e: self.iniciar_processo())
        
        # Frame para busca detalhada (inicialmente escondido) - MESMO CONTAINER
        self.frame_busca_detalhada = tk.Frame(self.frame_campos_container)
        
        # Campos da busca detalhada
        frame_artista = tk.Frame(self.frame_busca_detalhada)
        frame_artista.pack(fill='x', pady=5)
        tk.Label(frame_artista, text="Artista:", font=('Arial', 9)).pack(side='left', padx=(0, 10))
        self.entrada_artista = tk.Entry(frame_artista, width=40, font=('Arial', 10))
        self.entrada_artista.pack(side='left', fill='x', expand=True)
        
        frame_titulo = tk.Frame(self.frame_busca_detalhada)
        frame_titulo.pack(fill='x', pady=5)
        tk.Label(frame_titulo, text="Título da Música:", font=('Arial', 9)).pack(side='left', padx=(0, 10))
        self.entrada_titulo = tk.Entry(frame_titulo, width=40, font=('Arial', 10))
        self.entrada_titulo.pack(side='left', fill='x', expand=True)
        
        frame_album = tk.Frame(self.frame_busca_detalhada)
        frame_album.pack(fill='x', pady=5)
        tk.Label(frame_album, text="Álbum (opcional):", font=('Arial', 9)).pack(side='left', padx=(0, 10))
        self.entrada_album = tk.Entry(frame_album, width=40, font=('Arial', 10))
        self.entrada_album.pack(side='left', fill='x', expand=True)
        
        frame_ano = tk.Frame(self.frame_busca_detalhada)
        frame_ano.pack(fill='x', pady=5)
        tk.Label(frame_ano, text="Ano (opcional):", font=('Arial', 9)).pack(side='left', padx=(0, 10))
        self.entrada_ano = tk.Entry(frame_ano, width=40, font=('Arial', 10))
        self.entrada_ano.pack(side='left', fill='x', expand=True)
        
        # Barra de progresso
        frame_progresso = tk.Frame(main_frame)
        frame_progresso.pack(fill='x', pady=15)
        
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
        self.entrada_pasta.insert(0, self.config.pasta_download)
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
        
        # Botões de ação
        frame_botoes = tk.Frame(main_frame)
        frame_botoes.pack(fill='x', pady=15)
        
        self.btn_principal = tk.Button(
            frame_botoes, 
            text="🎵 Baixar Música", 
            command=self.iniciar_processo,
            bg='#4CAF50', 
            fg='white',
            font=('Arial', 12, 'bold'),
            height=2
        )
        self.btn_principal.pack(fill='x')
        
        # Botão para ver log (apenas em modo debug)
        if self.config.DEBUG_MODE:
            btn_ver_log = tk.Button(
                main_frame, 
                text="📋 Ver Log de Debug", 
                command=self.ver_log_metadados,
                font=('Arial', 8),
                bg='#FF9800',
                fg='white'
            )
            btn_ver_log.pack(anchor='e', pady=(5, 0))
    
    def toggle_debug_mode(self):
        """Ativa/desativa o modo debug"""
        self.config.DEBUG_MODE = self.var_debug.get()
        self.config.salvar_configuracoes()
        if self.config.DEBUG_MODE:
            self.lbl_status.config(text="🔧 MODO DEBUG: Downloads serão simulados")
            # Mostra botão de log se não estiver visível
            if not hasattr(self, 'btn_ver_log_visible'):
                btn_ver_log = tk.Button(
                    self.janela, 
                    text="📋 Ver Log de Debug", 
                    command=self.ver_log_metadados,
                    font=('Arial', 8),
                    bg='#FF9800',
                    fg='white'
                )
                btn_ver_log.pack(anchor='e', padx=20, pady=(0, 5))
                self.btn_ver_log_visible = True
        else:
            self.lbl_status.config(text="✅ MODO NORMAL: Downloads reais ativados")
    
    def toggle_busca_detalhada(self):
        """Alterna entre busca rápida e detalhada - MESMA POSIÇÃO"""
        if self.var_busca_detalhada.get():
            self.frame_busca_rapida.pack_forget()
            self.frame_busca_detalhada.pack(fill='x')
            self.btn_principal.config(text="🔍 Buscar Músicas")
        else:
            self.frame_busca_detalhada.pack_forget()
            self.frame_busca_rapida.pack(fill='x')
            self.btn_principal.config(text="🎵 Baixar Música")
    
    def iniciar_processo(self):
        """Inicia o processo baseado no tipo de entrada"""
        if self.var_busca_detalhada.get():
            # Busca detalhada: sempre mostra seleção
            self.buscar_musicas()
        else:
            # Busca rápida: detecta se é URL ou busca
            input_text = self.entrada_principal.get().strip()
            if not input_text:
                self.atualizar_status_temporario("Digite algo para buscar!", 3)
                return
            
            tipo_entrada = self.downloader.detectar_tipo_entrada(input_text)
            
            if tipo_entrada == "url":
                # URL: baixa diretamente
                self.iniciar_download()
            else:
                # Nome de música: busca e baixa o primeiro resultado
                self.buscar_e_baixar_primeiro()
    
    def buscar_e_baixar_primeiro(self):
        """Busca e baixa o primeiro resultado automaticamente"""
        thread = threading.Thread(target=self._buscar_e_baixar_primeiro_thread)
        thread.daemon = True
        thread.start()
    
    def _buscar_e_baixar_primeiro_thread(self):
        """Thread para buscar e baixar primeiro resultado"""
        try:
            self.btn_principal.config(state='disabled')
            self.lbl_passo.config(text="Buscando melhor resultado...")
            self.lbl_status.config(text="")
            self.janela.update_idletasks()
            
            query = self.entrada_principal.get().strip()
            
            # Busca no YouTube
            resultados = self.downloader.buscar_resultados_youtube(query, limite=5)
            
            if not resultados:
                self.atualizar_status_temporario("Nenhum resultado encontrado!", 3)
                return
            
            # Pega o primeiro resultado (já ordenado por pontuação)
            melhor_resultado = resultados[0]
            
            self.lbl_passo.config(text=f"Baixando: {melhor_resultado['titulo']}")
            
            if self.config.DEBUG_MODE:
                self.lbl_status.config(text="🔧 DEBUG: Simulando download...")
            else:
                self.lbl_status.config(text="Baixando música...")
                
            self.janela.update_idletasks()
            
            # Baixa o resultado
            self.iniciar_download_com_url(melhor_resultado['url'])
            
        except Exception as e:
            self.atualizar_status_temporario(f"Erro na busca: {str(e)}", 5)
        finally:
            self.btn_principal.config(state='normal')
    
    def buscar_musicas(self):
        """Busca músicas e mostra resultados para seleção (apenas busca detalhada)"""
        thread = threading.Thread(target=self._buscar_musicas_thread)
        thread.daemon = True
        thread.start()
    
    def _buscar_musicas_thread(self):
        """Thread para busca de músicas (busca detalhada)"""
        try:
            self.btn_principal.config(state='disabled')
            self.lbl_passo.config(text="Buscando músicas...")
            self.lbl_status.config(text="")
            self.janela.update_idletasks()
            
            # Só permite busca detalhada se o checkbox estiver marcado
            if not self.var_busca_detalhada.get():
                self.atualizar_status_temporario("Ative a busca detalhada primeiro!", 3)
                return
            
            artista = self.entrada_artista.get().strip()
            titulo = self.entrada_titulo.get().strip()
            
            if not artista or not titulo:
                self.atualizar_status_temporario("Artista e Título são obrigatórios!", 3)
                return
            
            album = self.entrada_album.get().strip()
            ano = self.entrada_ano.get().strip()
            
            query = f"{artista} - {titulo}"
            if album:
                query += f" {album}"
            if ano:
                query += f" {ano}"
            
            # Busca no YouTube
            resultados = self.downloader.buscar_resultados_youtube(query)
            
            if not resultados:
                self.atualizar_status_temporario("Nenhum resultado encontrado!", 3)
                return
            
            self.resultados_disponiveis = resultados
            
            # Mostra resultados para seleção
            self.mostrar_resultados_selecao(resultados)
            
            self.lbl_passo.config(text=f"Encontrados {len(resultados)} resultados")
            
            if self.config.DEBUG_MODE:
                self.lbl_status.config(text="🔧 DEBUG: Modo simulação ativo")
            else:
                self.lbl_status.config(text="Selecione uma música para baixar")
            
        except Exception as e:
            self.atualizar_status_temporario(f"Erro na busca: {str(e)}", 5)
        finally:
            self.btn_principal.config(state='normal')
    
    def mostrar_resultados_selecao(self, resultados):
        """Mostra resultados em uma janela para seleção"""
        selecao_window = tk.Toplevel(self.janela)
        selecao_window.title("Selecione a Música para Download")
        selecao_window.geometry("800x500")
        
        # Frame principal
        main_frame = tk.Frame(selecao_window)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="Selecione a música desejada:", 
                font=('Arial', 11, 'bold')).pack(anchor='w', pady=(0, 10))
        
        # Lista de resultados
        frame_lista = tk.Frame(main_frame)
        frame_lista.pack(fill='both', expand=True, pady=5)
        
        # Treeview para mostrar resultados
        columns = ('#1', '#2', '#3', '#4', '#5')
        tree = ttk.Treeview(frame_lista, columns=columns, show='headings', height=15)
        
        tree.heading('#1', text='#')
        tree.heading('#2', text='Título')
        tree.heading('#3', text='Canal')
        tree.heading('#4', text='Duração')
        tree.heading('#5', text='Pontuação')
        
        tree.column('#1', width=40)
        tree.column('#2', width=350)
        tree.column('#3', width=150)
        tree.column('#4', width=80)
        tree.column('#5', width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Preenche a lista
        for resultado in resultados:
            tree.insert('', 'end', values=(
                resultado['indice'],
                resultado['titulo'],
                resultado['canal'],
                resultado['duracao'],
                resultado['pontuacao']
            ))
        
        # Frame de botões
        frame_botoes = tk.Frame(main_frame)
        frame_botoes.pack(fill='x', pady=10)
        
        btn_selecionar = tk.Button(
            frame_botoes,
            text="✅ Selecionar e Baixar",
            command=lambda: self.selecionar_resultado(tree, selecao_window),
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold')
        )
        btn_selecionar.pack(side='left', padx=(0, 10))
        
        btn_cancelar = tk.Button(
            frame_botoes,
            text="❌ Cancelar",
            command=selecao_window.destroy,
            font=('Arial', 10)
        )
        btn_cancelar.pack(side='left')
        
        # Double-click para seleção rápida
        tree.bind('<Double-1>', lambda e: self.selecionar_resultado(tree, selecao_window))
    
    def selecionar_resultado(self, tree, window):
        """Seleciona o resultado escolhido pelo usuário"""
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Seleção", "Por favor, selecione uma música.")
            return
        
        item = tree.item(selection[0])
        valores = item['values']
        indice = valores[0] - 1  # Converte para índice da lista
        
        if 0 <= indice < len(self.resultados_disponiveis):
            resultado_selecionado = self.resultados_disponiveis[indice]
            window.destroy()
            self.iniciar_download_com_url(resultado_selecionado['url'])
    
    def iniciar_download_com_url(self, url):
        """Inicia o download com uma URL específica"""
        self.entrada_principal.delete(0, tk.END)
        self.entrada_principal.insert(0, url)
        self.iniciar_download()
    
    def iniciar_download(self):
        """Inicia o download da música"""
        thread = threading.Thread(target=self._download_thread)
        thread.daemon = True
        thread.start()
    
    def _download_thread(self):
        """Thread para download da música - AGORA COM DOWNLOAD REAL"""
        try:
            self.btn_principal.config(state='disabled')
            url = self.entrada_principal.get().strip()
            if not url:
                self.atualizar_status_temporario("URL vazia!", 3)
                return
            
            self.lbl_passo.config(text="Iniciando download...")
            
            if self.config.DEBUG_MODE:
                # MODO DEBUG: Simula download
                self.lbl_status.config(text="🔧 DEBUG: Simulando download...")
                self.janela.update_idletasks()
                
                # Simula progresso
                for i in range(0, 101, 10):
                    self.progresso['value'] = i
                    self.janela.update_idletasks()
                    threading.Event().wait(0.3)  # Pequena pausa
                
                self.atualizar_status_temporario("🔧 DEBUG: Download simulado com sucesso! 🎵", 5)
                self.lbl_passo.config(text="Pronto para baixar")
                
            else:
                # MODO NORMAL: Download real
                self.lbl_status.config(text="Baixando música...")
                self.janela.update_idletasks()
                
                # Configurações do download real
                pasta_download = self.entrada_pasta.get().strip()
                if not pasta_download:
                    pasta_download = self.config.pasta_download
                
                # Cria pasta se não existir
                if not os.path.exists(pasta_download):
                    os.makedirs(pasta_download)
                
                opcoes = {
                    'format': 'bestaudio/best',
                    'outtmpl': os.path.join(pasta_download, '%(title)s.%(ext)s'),
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                    'progress_hooks': [self.hook_progresso],
                }
                
                # Executa o download real
                with yt_dlp.YoutubeDL(opcoes) as ydl:
                    ydl.download([url])
                
                self.atualizar_status_temporario("✅ Download real concluído com sucesso! 🎵", 5)
                self.lbl_passo.config(text="Pronto para baixar")
                
        except Exception as e:
            error_msg = f"Erro no download: {str(e)}"
            if self.config.DEBUG_MODE:
                error_msg = f"🔧 DEBUG - Erro simulado: {str(e)}"
            self.atualizar_status_temporario(error_msg, 5)
            self.lbl_passo.config(text="Erro no download")
        finally:
            self.btn_principal.config(state='normal')
            self.progresso['value'] = 0

    def hook_progresso(self, d):
        """Hook para acompanhar o progresso do download real"""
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
    
    def selecionar_pasta(self):
        """Abre diálogo para selecionar pasta de download"""
        pasta = filedialog.askdirectory(initialdir=self.config.pasta_download)
        if pasta:
            self.config.pasta_download = pasta
            self.entrada_pasta.delete(0, tk.END)
            self.entrada_pasta.insert(0, pasta)
            self.config.salvar_configuracoes()
    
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
    
    def ver_log_metadados(self):
        """Abre uma janela para visualizar o log de metadados"""
        log_window = tk.Toplevel(self.janela)
        log_window.title("Log de Metadados - Últimas Buscas")
        log_window.geometry("700x500")
        
        text_area = scrolledtext.ScrolledText(log_window, wrap=tk.WORD, width=80, height=30)
        text_area.pack(padx=10, pady=10, fill='both', expand=True)
        
        try:
            if self.config.log_file.exists():
                with open(self.config.log_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    text_area.insert(tk.END, content)
            else:
                text_area.insert(tk.END, "Arquivo de log não encontrado. Faça algumas buscas primeiro.")
        except Exception as e:
            text_area.insert(tk.END, f"Erro ao ler log: {e}")
        
        text_area.config(state=tk.DISABLED)
    
    def atualizar_status_temporario(self, mensagem, tempo=5):
        """Atualiza o status temporariamente e depois limpa"""
        self.lbl_status.config(text=mensagem)
        self.janela.after(tempo * 1000, lambda: self.lbl_status.config(text=""))
    
    def baixar_selecionado(self):
        """Baixa a música atualmente selecionada"""
        pass