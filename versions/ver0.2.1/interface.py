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
        self.janela.geometry("700x650")
        
        self.resultados_disponiveis = []
        self.criar_widgets()
    
    def criar_widgets(self):
        """Cria todos os widgets da interface com abas"""
        # Frame principal
        main_frame = tk.Frame(self.janela)
        main_frame.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Checkbox para modo debug
        self.var_debug = tk.BooleanVar(value=self.config.DEBUG_MODE)
        chk_debug = tk.Checkbutton(
            main_frame, 
            text="Modo Debug (simula downloads)", 
            variable=self.var_debug,
            command=self.toggle_debug_mode,
            font=('Arial', 9)
        )
        chk_debug.pack(anchor='w', pady=(0, 10))
        
        # Notebook (Abas)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True, pady=(0, 15))
        
        # Aba 1: Busca Rápida
        self.aba_rapida = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_rapida, text="🎵 Busca Rápida")
        self.criar_aba_rapida()
        
        # Aba 2: Busca Detalhada
        self.aba_detalhada = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_detalhada, text="🔍 Busca Detalhada")
        self.criar_aba_detalhada()
        
        # Aba 3: Playlist
        self.aba_playlist = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_playlist, text="📜 Playlist")
        self.criar_aba_playlist()
        
        # Barra de progresso (compartilhada entre abas)
        frame_progresso = tk.Frame(main_frame)
        frame_progresso.pack(fill='x', pady=10)
        
        self.lbl_passo = tk.Label(frame_progresso, text="Pronto para baixar", fg='green', font=('Arial', 9))
        self.lbl_passo.pack(anchor='w', pady=(0, 5))
        
        self.progresso = ttk.Progressbar(frame_progresso, mode='determinate')
        self.progresso.pack(fill='x', pady=(0, 5))
        
        self.lbl_status = tk.Label(frame_progresso, text="", font=('Arial', 9))
        self.lbl_status.pack(anchor='w')
        
        # Frame para pasta de download (compartilhada)
        frame_pasta = tk.Frame(main_frame)
        frame_pasta.pack(fill='x', pady=5)
        
        tk.Label(frame_pasta, text="Pasta onde salvar:", font=('Arial', 9)).pack(anchor='w')
        
        frame_pasta_path = tk.Frame(frame_pasta)
        frame_pasta_path.pack(fill='x', pady=5)
        
        self.entrada_pasta = tk.Entry(frame_pasta_path, width=50, font=('Arial', 9))
        self.entrada_pasta.insert(0, self.config.pasta_download)
        self.entrada_pasta.pack(side='left', fill='x', expand=True)
        
        # Botão "x" para limpar pasta
        btn_limpar_pasta = tk.Button(
            frame_pasta_path,
            text="✕",
            command=lambda: self.entrada_pasta.delete(0, tk.END),
            width=2,
            font=('Arial', 8),
            bg='#f44336',
            fg='white'
        )
        btn_limpar_pasta.pack(side='left', padx=(5, 0))
        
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
    
    def criar_campo_com_x(self, frame, label_text, var_check=None):
        """Cria um campo de entrada com label e botão X para limpar"""
        subframe = tk.Frame(frame)
        subframe.pack(fill='x', pady=3)
        
        # Checkbox para habilitar campo (se fornecido)
        if var_check is not None:
            check = tk.Checkbutton(
                subframe,
                variable=var_check,
                font=('Arial', 8),
                command=lambda: self.toggle_campo_entrada(entrada, btn_limpar, var_check.get())
            )
            check.pack(side='left', padx=(0, 5))
        
        # Label
        label = tk.Label(subframe, text=label_text, font=('Arial', 9), width=15, anchor='w')
        label.pack(side='left', padx=(0, 5))
        
        # Campo de entrada
        entrada = tk.Entry(subframe, font=('Arial', 9))
        entrada.pack(side='left', fill='x', expand=True)
        
        # Botão X para limpar
        btn_limpar = tk.Button(
            subframe,
            text="✕",
            command=lambda: entrada.delete(0, tk.END),
            width=2,
            font=('Arial', 8),
            bg='#f44336',
            fg='white'
        )
        btn_limpar.pack(side='left', padx=(5, 0))
        
        # Configura estado inicial baseado no checkbox
        if var_check is not None:
            self.toggle_campo_entrada(entrada, btn_limpar, var_check.get())
        
        return entrada
    
    def toggle_campo_entrada(self, entrada, botao_limpar, habilitado):
        """Habilita ou desabilita um campo de entrada baseado no checkbox"""
        if habilitado:
            entrada.config(state='normal', bg='white')
            botao_limpar.config(state='normal', bg='#f44336')
        else:
            entrada.config(state='disabled', bg='#f0f0f0')
            botao_limpar.config(state='disabled', bg='#cccccc')
            entrada.delete(0, tk.END)  # Limpa o campo quando desabilitado
    
    def criar_aba_rapida(self):
        """Cria a aba de busca rápida"""
        frame_conteudo = tk.Frame(self.aba_rapida)
        frame_conteudo.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(frame_conteudo, text="Artista - Nome da Música ou URL:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 10))
        
        frame_entrada = tk.Frame(frame_conteudo)
        frame_entrada.pack(fill='x', pady=(0, 15))
        
        self.entrada_rapida = tk.Entry(frame_entrada, font=('Arial', 11))
        self.entrada_rapida.pack(side='left', fill='x', expand=True)
        self.entrada_rapida.bind('<Return>', lambda e: self.iniciar_download_rapido())
        
        # Botão X para limpar
        btn_limpar_rapida = tk.Button(
            frame_entrada,
            text="✕",
            command=lambda: self.entrada_rapida.delete(0, tk.END),
            width=3,
            font=('Arial', 9),
            bg='#f44336',
            fg='white'
        )
        btn_limpar_rapida.pack(side='left', padx=(5, 0))
        
        # Botão de ação
        self.btn_rapida = tk.Button(
            frame_conteudo, 
            text="🎵 Baixar Música", 
            command=self.iniciar_download_rapido,
            bg='#4CAF50', 
            fg='white',
            font=('Arial', 11, 'bold'),
            height=2
        )
        self.btn_rapida.pack(fill='x', pady=(10, 0))
        
        # Dica
        lbl_dica = tk.Label(frame_conteudo, 
                          text="💡 Dica: Use 'Artista - Música' ou cole URL direta",
                          font=('Arial', 8), fg='gray')
        lbl_dica.pack(anchor='w', pady=(10, 0))
    
    def criar_aba_detalhada(self):
        """Cria a aba de busca detalhada"""
        frame_conteudo = tk.Frame(self.aba_detalhada)
        frame_conteudo.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(frame_conteudo, text="Busca Avançada por Metadados:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 15))
        
        # Variáveis para checkboxes
        self.var_artista = tk.BooleanVar(value=True)
        self.var_titulo = tk.BooleanVar(value=True)
        self.var_album = tk.BooleanVar(value=False)
        self.var_ano = tk.BooleanVar(value=False)
        self.var_genero = tk.BooleanVar(value=False)
        
        # Campos com checkboxes
        self.entrada_artista = self.criar_campo_com_x(frame_conteudo, "Artista:", self.var_artista)
        self.entrada_titulo = self.criar_campo_com_x(frame_conteudo, "Título:", self.var_titulo)
        self.entrada_album = self.criar_campo_com_x(frame_conteudo, "Álbum:", self.var_album)
        self.entrada_ano = self.criar_campo_com_x(frame_conteudo, "Ano:", self.var_ano)
        self.entrada_genero = self.criar_campo_com_x(frame_conteudo, "Gênero:", self.var_genero)
        
        # Botão de ação
        self.btn_detalhada = tk.Button(
            frame_conteudo, 
            text="🔍 Buscar Músicas", 
            command=self.buscar_detalhada,
            bg='#2196F3', 
            fg='white',
            font=('Arial', 11, 'bold'),
            height=2
        )
        self.btn_detalhada.pack(fill='x', pady=(20, 0))
        
        # Dica
        lbl_dica = tk.Label(frame_conteudo, 
                          text="💡 Marque apenas os campos que deseja incluir na busca",
                          font=('Arial', 8), fg='gray')
        lbl_dica.pack(anchor='w', pady=(10, 0))
    
    def criar_aba_playlist(self):
        """Cria a aba de download de playlists"""
        frame_conteudo = tk.Frame(self.aba_playlist)
        frame_conteudo.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(frame_conteudo, text="URL da Playlist do YouTube:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 10))
        
        frame_entrada = tk.Frame(frame_conteudo)
        frame_entrada.pack(fill='x', pady=(0, 15))
        
        self.entrada_playlist = tk.Entry(frame_entrada, font=('Arial', 11))
        self.entrada_playlist.pack(side='left', fill='x', expand=True)
        
        # Botão X para limpar
        btn_limpar_playlist = tk.Button(
            frame_entrada,
            text="✕",
            command=lambda: self.entrada_playlist.delete(0, tk.END),
            width=3,
            font=('Arial', 9),
            bg='#f44336',
            fg='white'
        )
        btn_limpar_playlist.pack(side='left', padx=(5, 0))
        
        # Opções da playlist
        frame_opcoes = tk.Frame(frame_conteudo)
        frame_opcoes.pack(fill='x', pady=10)
        
        self.var_metadados_auto = tk.BooleanVar(value=True)
        chk_metadados = tk.Checkbutton(
            frame_opcoes,
            text="Buscar metadados automaticamente para cada música",
            variable=self.var_metadados_auto,
            font=('Arial', 9)
        )
        chk_metadados.pack(anchor='w')
        
        self.var_limit_playlist = tk.BooleanVar(value=False)
        self.var_limit_num = tk.IntVar(value=10)
        
        frame_limite = tk.Frame(frame_opcoes)
        frame_limite.pack(fill='x', pady=5)
        
        chk_limite = tk.Checkbutton(
            frame_limite,
            text="Limitar a",
            variable=self.var_limit_playlist,
            font=('Arial', 9)
        )
        chk_limite.pack(side='left')
        
        spin_limite = tk.Spinbox(
            frame_limite,
            from_=1,
            to=100,
            textvariable=self.var_limit_num,
            width=5,
            font=('Arial', 9)
        )
        spin_limite.pack(side='left', padx=(5, 5))
        
        tk.Label(frame_limite, text="músicas", font=('Arial', 9)).pack(side='left')
        
        # Botão de ação
        self.btn_playlist = tk.Button(
            frame_conteudo, 
            text="📥 Baixar Playlist", 
            command=self.baixar_playlist,
            bg='#9C27B0', 
            fg='white',
            font=('Arial', 11, 'bold'),
            height=2
        )
        self.btn_playlist.pack(fill='x', pady=(10, 0))
        
        # Dica
        lbl_dica = tk.Label(frame_conteudo, 
                          text="💡 Cole a URL completa da playlist do YouTube",
                          font=('Arial', 8), fg='gray')
        lbl_dica.pack(anchor='w', pady=(10, 0))
    
    def toggle_debug_mode(self):
        """Ativa/desativa o modo debug"""
        self.config.DEBUG_MODE = self.var_debug.get()
        self.config.salvar_configuracoes()
        if self.config.DEBUG_MODE:
            self.lbl_status.config(text="🔧 MODO DEBUG: Downloads serão simulados")
        else:
            self.lbl_status.config(text="✅ MODO NORMAL: Downloads reais ativados")
    
    def iniciar_download_rapido(self):
        """Inicia download da aba rápida"""
        input_text = self.entrada_rapida.get().strip()
        if not input_text:
            self.atualizar_status_temporario("Digite algo para buscar!", 3)
            return
        
        tipo_entrada = self.downloader.detectar_tipo_entrada(input_text)
        
        if tipo_entrada == "url":
            # URL: baixa diretamente
            self.iniciar_download_com_url(input_text)
        else:
            # Formato "Artista - Música": busca e baixa primeiro resultado
            thread = threading.Thread(target=self._processar_busca_rapida, args=(input_text,))
            thread.daemon = True
            thread.start()
    
    def _processar_busca_rapida(self, query):
        """Processa busca rápida no formato Artista - Música"""
        try:
            self.btn_rapida.config(state='disabled')
            self.lbl_passo.config(text="Buscando melhor resultado...")
            self.lbl_status.config(text="")
            self.janela.update_idletasks()
            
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
            self.btn_rapida.config(state='normal')
    
    def buscar_detalhada(self):
        """Busca detalhada com campos selecionados"""
        thread = threading.Thread(target=self._buscar_detalhada_thread)
        thread.daemon = True
        thread.start()
    
    def _buscar_detalhada_thread(self):
        """Thread para busca detalhada"""
        try:
            self.btn_detalhada.config(state='disabled')
            self.lbl_passo.config(text="Buscando músicas...")
            self.lbl_status.config(text="")
            self.janela.update_idletasks()
            
            # Constrói query baseada nos campos selecionados
            query_parts = []
            
            if self.var_artista.get() and self.entrada_artista.get().strip():
                query_parts.append(self.entrada_artista.get().strip())
            
            if self.var_titulo.get() and self.entrada_titulo.get().strip():
                query_parts.append(self.entrada_titulo.get().strip())
            
            if self.var_album.get() and self.entrada_album.get().strip():
                query_parts.append(self.entrada_album.get().strip())
            
            if self.var_ano.get() and self.entrada_ano.get().strip():
                query_parts.append(self.entrada_ano.get().strip())
            
            if self.var_genero.get() and self.entrada_genero.get().strip():
                query_parts.append(self.entrada_genero.get().strip())
            
            if not query_parts:
                self.atualizar_status_temporario("Selecione pelo menos um campo para buscar!", 3)
                return
            
            query = " ".join(query_parts)
            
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
            self.btn_detalhada.config(state='normal')
    
    def baixar_playlist(self):
        """Inicia download de playlist"""
        thread = threading.Thread(target=self._baixar_playlist_thread)
        thread.daemon = True
        thread.start()
    
    def _baixar_playlist_thread(self):
        """Thread para download de playlist"""
        try:
            self.btn_playlist.config(state='disabled')
            url_playlist = self.entrada_playlist.get().strip()
            
            if not url_playlist:
                self.atualizar_status_temporario("Cole a URL da playlist!", 3)
                return
            
            if "list=" not in url_playlist:
                self.atualizar_status_temporario("URL de playlist inválida!", 3)
                return
            
            self.lbl_passo.config(text="Processando playlist...")
            self.lbl_status.config(text="Obtendo informações da playlist...")
            self.janela.update_idletasks()
            
            if self.config.DEBUG_MODE:
                # Simula playlist
                self.lbl_status.config(text="🔧 DEBUG: Simulando download de playlist...")
                for i in range(5):
                    self.lbl_passo.config(text=f"Simulando download da música {i+1}/5")
                    self.progresso['value'] = (i + 1) * 20
                    self.janela.update_idletasks()
                    threading.Event().wait(1)
                
                self.atualizar_status_temporario("🔧 DEBUG: Playlist simulada com sucesso! 📜", 5)
            else:
                # Download real da playlist
                self.baixar_playlist_real(url_playlist)
            
            self.lbl_passo.config(text="Pronto para baixar")
            
        except Exception as e:
            self.atualizar_status_temporario(f"Erro na playlist: {str(e)}", 5)
        finally:
            self.btn_playlist.config(state='normal')
            self.progresso['value'] = 0
    
    def baixar_playlist_real(self, url_playlist):
        """Faz download direto de uma playlist - SEM busca inteligente"""
        try:
            pasta_download = self.entrada_pasta.get().strip() or self.config.pasta_download
            
            # Configurações SIMPLES para playlist - download direto
            opcoes = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(pasta_download, '%(playlist_title)s', '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'ignoreerrors': True,  # Pula músicas com erro
                'no_warnings': True,
            }
            
            # Limita número de músicas se solicitado
            if self.var_limit_playlist.get():
                opcoes['playlistend'] = self.var_limit_num.get()
            
            # Contadores para progresso
            musicas_baixadas = 0
            musicas_com_erro = 0
            
            def hook_progresso_simples(d):
                """Hook simples para mostrar progresso"""
                nonlocal musicas_baixadas, musicas_com_erro
                
                if d['status'] == 'downloading':
                    if 'filename' in d:
                        nome_arquivo = os.path.basename(d['filename'])
                        # Mostra apenas o nome do arquivo sendo baixado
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
                    musicas_baixadas += 1
                    self.lbl_passo.config(text=f"Convertendo música {musicas_baixadas}")
                    self.janela.update_idletasks()
                
                elif d['status'] == 'error':
                    musicas_com_erro += 1
                    self.lbl_status.config(text=f"⚠️ Pulando música indisponível ({musicas_com_erro})")
                    self.janela.update_idletasks()
            
            opcoes['progress_hooks'] = [hook_progresso_simples]
            
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                self.lbl_passo.config(text="Iniciando download da playlist...")
                self.lbl_status.config(text="Baixando músicas diretamente da playlist...")
                self.janela.update_idletasks()
                
                # Download DIRETO - sem processamento adicional
                ydl.download([url_playlist])
                
                # Mensagem final simples
                if musicas_com_erro > 0:
                    mensagem = f"✅ Download concluído! {musicas_baixadas} músicas salvas ({musicas_com_erro} puladas)"
                else:
                    mensagem = f"✅ Playlist baixada com sucesso! {musicas_baixadas} músicas salvas"
                
                self.atualizar_status_temporario(mensagem, 6)
                
        except Exception as e:
            raise Exception(f"Erro ao baixar playlist: {str(e)}")
    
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
        # Limpa campo da aba rápida e insere a URL
        self.entrada_rapida.delete(0, tk.END)
        self.entrada_rapida.insert(0, url)
        self.iniciar_download()
    
    def iniciar_download(self):
        """Inicia o download da música"""
        thread = threading.Thread(target=self._download_thread)
        thread.daemon = True
        thread.start()
    
    def _download_thread(self):
        """Thread para download da música - AGORA COM DOWNLOAD REAL"""
        try:
            # Desabilita todos os botões principais
            self.btn_rapida.config(state='disabled')
            self.btn_detalhada.config(state='disabled')
            self.btn_playlist.config(state='disabled')
            
            url = self.entrada_rapida.get().strip()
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
            # Reabilita todos os botões
            self.btn_rapida.config(state='normal')
            self.btn_detalhada.config(state='normal')
            self.btn_playlist.config(state='normal')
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