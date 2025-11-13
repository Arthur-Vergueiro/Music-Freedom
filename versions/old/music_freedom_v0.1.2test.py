import yt_dlp
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os
import json
from pathlib import Path
import re
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, TIT2, TPE1, TALB, TYER, TRCK, TCON
import requests
import time
from datetime import datetime

class DownloaderApp:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Music Downloader Pro")
        self.janela.geometry("600x600")
        
        # Configurações
        self.config_file = Path("config.json")
        self.log_file = Path("metadados_debug.log")
        self.DEBUG_MODE = True  # Mude para False para desativar debug
        self.carregar_configuracoes()
        
        self.resultados_disponiveis = []
        self.criar_widgets()
        
    def carregar_configuracoes(self):
        """Carrega as configurações salvas ou usa a pasta de Músicas do sistema"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.pasta_download = config.get('pasta_download', self.obter_pasta_musicas())
                    self.DEBUG_MODE = config.get('debug_mode', True)  # Carrega configuração do debug
            else:
                self.pasta_download = self.obter_pasta_musicas()
        except:
            self.pasta_download = self.obter_pasta_musicas()
    
    def obter_pasta_musicas(self):
        """Obtém a pasta de Músicas padrão do sistema em qualquer idioma"""
        try:
            import ctypes
            from ctypes import wintypes, windll
            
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
    
    def log_metadados(self, titulo, dados):
        """Registra os metadados encontrados em um arquivo de log (apenas se DEBUG_MODE=True)"""
        if not self.DEBUG_MODE:
            return
            
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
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
    
    def criar_widgets(self):
        # Frame principal
        main_frame = tk.Frame(self.janela)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Checkbox para modo debug
        self.var_debug = tk.BooleanVar(value=self.DEBUG_MODE)
        chk_debug = tk.Checkbutton(
            main_frame, 
            text="Modo Debug (registra logs detalhados)", 
            variable=self.var_debug,
            command=self.toggle_debug_mode,
            font=('Arial', 9)
        )
        chk_debug.pack(anchor='w', pady=(0, 10))
        
        # Checkbox para busca detalhada
        self.var_busca_detalhada = tk.BooleanVar(value=False)
        chk_busca_detalhada = tk.Checkbutton(
            main_frame, 
            text="Busca Detalhada (mais campos para refinar)", 
            variable=self.var_busca_detalhada,
            command=self.toggle_busca_detalhada,
            font=('Arial', 9)
        )
        chk_busca_detalhada.pack(anchor='w', pady=(0, 10))
        
        # Frame para busca rápida (padrão)
        self.frame_busca_rapida = tk.Frame(main_frame)
        self.frame_busca_rapida.pack(fill='x', pady=(0, 15))
        
        tk.Label(self.frame_busca_rapida, text="Digite o nome da música ou cole a URL:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 8))
        
        self.entrada_principal = tk.Entry(self.frame_busca_rapida, width=60, font=('Arial', 11))
        self.entrada_principal.pack(fill='x', pady=(0, 5))
        self.entrada_principal.bind('<Return>', lambda e: self.iniciar_download())
        
        # Frame para busca detalhada (inicialmente escondido)
        self.frame_busca_detalhada = tk.Frame(main_frame)
        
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
        
        # Frame para seleção de resultados
        self.frame_selecao = tk.Frame(main_frame)
        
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
        
        # Botões de ação
        frame_botoes = tk.Frame(main_frame)
        frame_botoes.pack(fill='x', pady=15)
        
        self.btn_buscar = tk.Button(
            frame_botoes, 
            text="🔍 Buscar Músicas", 
            command=self.buscar_musicas,
            bg='#2196F3', 
            fg='white',
            font=('Arial', 10, 'bold'),
            width=15
        )
        self.btn_buscar.pack(side='left', padx=(0, 10))
        
        self.btn_baixar = tk.Button(
            frame_botoes, 
            text="🎵 Baixar Selecionado", 
            command=self.baixar_selecionado,
            bg='#4CAF50', 
            fg='white',
            font=('Arial', 10, 'bold'),
            width=15,
            state='disabled'
        )
        self.btn_baixar.pack(side='left', padx=(0, 10))
        
        btn_ver_log = tk.Button(
            frame_botoes, 
            text="📋 Ver Log", 
            command=self.ver_log_metadados,
            font=('Arial', 10),
            bg='#FF9800',
            fg='white',
            width=10
        )
        btn_ver_log.pack(side='left')
    
    def toggle_debug_mode(self):
        """Ativa/desativa o modo debug"""
        self.DEBUG_MODE = self.var_debug.get()
        self.salvar_configuracoes()
        if self.DEBUG_MODE:
            self.lbl_status.config(text="Modo Debug Ativado")
        else:
            self.lbl_status.config(text="Modo Debug Desativado")
    
    def toggle_busca_detalhada(self):
        """Alterna entre busca rápida e detalhada"""
        if self.var_busca_detalhada.get():
            self.frame_busca_rapida.pack_forget()
            self.frame_busca_detalhada.pack(fill='x', pady=(0, 15))
        else:
            self.frame_busca_detalhada.pack_forget()
            self.frame_busca_rapida.pack(fill='x', pady=(0, 15))
    
    def ver_log_metadados(self):
        """Abre uma janela para visualizar o log de metadados"""
        log_window = tk.Toplevel(self.janela)
        log_window.title("Log de Metadados - Últimas Buscas")
        log_window.geometry("700x500")
        
        text_area = scrolledtext.ScrolledText(log_window, wrap=tk.WORD, width=80, height=30)
        text_area.pack(padx=10, pady=10, fill='both', expand=True)
        
        try:
            if self.log_file.exists():
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    text_area.insert(tk.END, content)
            else:
                text_area.insert(tk.END, "Arquivo de log não encontrado. Faça algumas buscas primeiro.")
        except Exception as e:
            text_area.insert(tk.END, f"Erro ao ler log: {e}")
        
        text_area.config(state=tk.DISABLED)
    
    def buscar_musicas(self):
        """Busca músicas e mostra resultados para seleção"""
        thread = threading.Thread(target=self._buscar_musicas_thread)
        thread.daemon = True
        thread.start()
    
    def _buscar_musicas_thread(self):
        """Thread para busca de músicas"""
        try:
            self.btn_buscar.config(state='disabled')
            self.lbl_passo.config(text="Buscando músicas...")
            self.lbl_status.config(text="")
            self.janela.update_idletasks()
            
            # Obtém parâmetros da busca
            if self.var_busca_detalhada.get():
                artista = self.entrada_artista.get().strip()
                titulo = self.entrada_titulo.get().strip()
                album = self.entrada_album.get().strip()
                ano = self.entrada_ano.get().strip()
                
                if not artista or not titulo:
                    self.atualizar_status_temporario("Artista e Título são obrigatórios!", 3)
                    return
                
                query = f"{artista} - {titulo}"
                if album:
                    query += f" {album}"
                if ano:
                    query += f" {ano}"
            else:
                query = self.entrada_principal.get().strip()
                if not query:
                    self.atualizar_status_temporario("Digite algo para buscar!", 3)
                    return
            
            # Busca no YouTube
            resultados = self.buscar_resultados_youtube(query)
            
            if not resultados:
                self.atualizar_status_temporario("Nenhum resultado encontrado!", 3)
                return
            
            self.resultados_disponiveis = resultados
            
            # Mostra resultados para seleção
            self.mostrar_resultados_selecao(resultados)
            
            self.lbl_passo.config(text=f"Encontrados {len(resultados)} resultados")
            self.lbl_status.config(text="Selecione uma música para baixar")
            
        except Exception as e:
            self.atualizar_status_temporario(f"Erro na busca: {str(e)}", 5)
        finally:
            self.btn_buscar.config(state='normal')
    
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
                        # Calcula pontuação inteligente
                        pontuacao = self.calcular_pontuacao_resultado(entry, query)
                        
                        resultado = {
                            'indice': i + 1,
                            'titulo': entry.get('title', ''),
                            'canal': entry.get('uploader', ''),
                            'url': entry.get('webpage_url', ''),
                            'duracao': self.formatar_duracao(entry.get('duration', 0)),
                            'visualizacoes': f"{entry.get('view_count', 0):,}",
                            'pontuacao': pontuacao,
                            'detalhes': f"Canal: {entry.get('uploader', '')} | Duração: {self.formatar_duracao(entry.get('duration', 0))} | Views: {entry.get('view_count', 0):,}"
                        }
                        resultados.append(resultado)
                
                # Ordena por pontuação
                resultados.sort(key=lambda x: x['pontuacao'], reverse=True)
                
                # LOG: Resultados da busca
                self.log_metadados(f"Busca YouTube: {query}", resultados)
                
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
        
        # Bonus por canal oficial (contém nome do artista)
        if self.var_busca_detalhada.get():
            artista = self.entrada_artista.get().strip().lower()
            if artista and artista in canal:
                pontuacao += 15  # Grande bonus por canal oficial
        
        # Bonus por "audio" no título
        if 'audio' in titulo:
            pontuacao += 3
        
        # Bonus por duração razoável (2-10 minutos)
        if 120 <= duracao <= 600:
            pontuacao += 5
        elif duracao > 600:  # Muito longo (possível compilação)
            pontuacao -= 5
        
        # Bonus por views (popularidade)
        views = entry.get('view_count', 0)
        if views > 100000:
            pontuacao += 3
        
        return pontuacao
    
    def formatar_duracao(self, segundos):
        """Formata duração de segundos para MM:SS"""
        if not segundos:
            return "N/A"
        minutos = segundos // 60
        segundos = segundos % 60
        return f"{minutos:02d}:{segundos:02d}"
    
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
        self.var_selecao = tk.StringVar()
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
    
    def baixar_selecionado(self):
        """Baixa a música atualmente selecionada (para uso futuro)"""
        pass
    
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
            query_original = None
            
            if tipo_entrada == "url":
                url = input_usuario
                self.lbl_passo.config(text="Processando URL...")
                self.lbl_status.config(text="Detectado: URL do YouTube")
            else:
                query_original = input_usuario
                self.lbl_passo.config(text="Buscando melhor versão da música...")
                self.lbl_status.config(text=f"Buscando: '{input_usuario}'")
                self.janela.update_idletasks()
                
                url = self.buscar_melhor_resultado(input_usuario)
                if not url:
                    self.atualizar_status_temporario("Nenhum resultado adequado encontrado!", 3)
                    self.lbl_passo.config(text="Pronto para baixar")
                    self.lbl_status.config(text="")
                    return
            
            # Obtém metadados avançados
            self.lbl_passo.config(text="Extraindo informações da música...")
            self.janela.update_idletasks()
            
            metadados = self.extrair_metadados_avancados(url, query_original)
            if not metadados:
                self.atualizar_status_temporario("Erro ao obter informações!", 3)
                return
            
            # Configura as opções do download
            opcoes = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': os.path.join(self.pasta_download, metadados['nome_arquivo'] + '.%(ext)s'),
                'progress_hooks': [self.hook_progresso],
            }
            
            # Atualiza a interface
            self.btn.config(state='disabled')
            self.progresso['value'] = 0
            self.lbl_passo.config(text=f"Baixando: {metadados['artista']} - {metadados['titulo']}")
            self.lbl_status.config(text=f"Fonte: {metadados.get('fonte_metadados', 'YouTube')}")
            self.janela.update_idletasks()
            
            # Executa o download
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.download([url])
            
            # Adiciona metadados ao arquivo MP3
            arquivo_mp3 = os.path.join(self.pasta_download, metadados['nome_arquivo'] + '.mp3')
            if os.path.exists(arquivo_mp3):
                self.lbl_passo.config(text="Adicionando metadados...")
                self.janela.update_idletasks()
                
                self.adicionar_metadados_mp3(arquivo_mp3, metadados)
            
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
    # Instale as dependências necessárias:
    # pip install yt-dlp mutagen requests
    janela = tk.Tk()
    app = DownloaderApp(janela)
    janela.mainloop()


    # ... (os métodos restantes permanecem similares, mas adaptados para o novo fluxo)

# Resto dos métodos (detectar_tipo_entrada, limpar_e_parse_nome_musica, etc.) 
# permanecem com a mesma lógica, mas agora integrados ao novo sistema de seleção