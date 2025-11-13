import yt_dlp
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext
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
        self.janela.title("Music Downloader Pro - Debug Mode")
        self.janela.geometry("500x400")
        
        # Configurações
        self.config_file = Path("config.json")
        self.log_file = Path("metadados_debug.log")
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
                'pasta_download': self.pasta_download
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
        except:
            pass
    
    def log_metadados(self, titulo, dados):
        """Registra os metadados encontrados em um arquivo de log"""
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
        # Frame principal com scroll
        main_frame = tk.Frame(self.janela)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Frame para entrada
        frame_entrada = tk.Frame(main_frame)
        frame_entrada.pack(fill='x', pady=(0, 15))
        
        tk.Label(frame_entrada, text="Digite o nome da música ou cole a URL:", 
                font=('Arial', 10, 'bold')).pack(anchor='w', pady=(0, 8))
        
        self.entrada_principal = tk.Entry(frame_entrada, width=60, font=('Arial', 11))
        self.entrada_principal.pack(fill='x', pady=(0, 5))
        self.entrada_principal.bind('<Return>', lambda e: self.iniciar_download())
        
        # Label informativa
        lbl_info = tk.Label(frame_entrada, 
                          text="🔍 Modo Debug Ativo - Verifique o arquivo metadados_debug.log", 
                          font=('Arial', 8), fg='blue')
        lbl_info.pack(anchor='w')
        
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
        
        # Botão para ver log
        btn_ver_log = tk.Button(
            frame_pasta,
            text="📋 Ver Log de Metadados",
            command=self.ver_log_metadados,
            font=('Arial', 8),
            bg='#FF9800',
            fg='white'
        )
        btn_ver_log.pack(anchor='e', pady=(5, 0))
        
        # Botão de download
        self.btn = tk.Button(
            main_frame, 
            text="🎵 Baixar Música", 
            command=self.iniciar_download, 
            bg='#4CAF50', 
            fg='white',
            font=('Arial', 12, 'bold'),
            height=2
        )
        self.btn.pack(fill='x', pady=(15, 0))
    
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
    
    def detectar_tipo_entrada(self, texto):
        """Detecta automaticamente se o input é URL ou nome de música"""
        texto = texto.strip().lower()
        
        padroes_url = [
            'http://', 'https://', 'youtube.com/', 'youtu.be/', 
            'www.youtube.com', 'm.youtube.com'
        ]
        
        for padrao in padroes_url:
            if padrao in texto:
                return "url"
        
        return "busca"
    
    def limpar_e_parse_nome_musica(self, texto):
        """Limpa e extrai informações do nome da música"""
        # Remove caracteres especiais mas mantém acentos
        texto = re.sub(r'[^\w\sàáâãèéêìíîòóôõùúûçÀÁÂÃÈÉÊÌÍÎÒÓÔÕÙÚÛÇ\-&]', '', texto)
        
        # Padrões para remover (versões indesejadas)
        padroes_remover = [
            r'\(?ao\s+vivo\)?', r'\(?live\)?',r'\(?demo\)?',
            r'\(?cover\)?', r'\(?lyric\s+video\)?', r'\(?letra\)?'
        ]
        
        for padrao in padroes_remover:
            texto = re.sub(padrao, '', texto, flags=re.IGNORECASE)
        
        # Remove espaços extras
        texto = re.sub(r'\s+', ' ', texto).strip()
        
        return texto
    
    def buscar_melhor_resultado(self, query):
        """Busca no YouTube e retorna o melhor resultado (evita versões ao vivo/acústico)"""
        try:
            opcoes_busca = {
                'format': 'bestaudio/best',
                'quiet': True,
                'no_warnings': True,
                'default_search': 'ytsearch10',
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(opcoes_busca) as ydl:
                info = ydl.extract_info(f"ytsearch10:{query}", download=False)
                
                # LOG: Resultados brutos do YouTube
                resultados_yt = []
                for i, entry in enumerate(info.get('entries', [])):
                    if entry:
                        resultados_yt.append({
                            'posicao': i + 1,
                            'titulo': entry.get('title', ''),
                            'canal': entry.get('uploader', ''),
                            'url': entry.get('webpage_url', ''),
                            'duracao': entry.get('duration', ''),
                            'visualizacoes': entry.get('view_count', '')
                        })
                
                self.log_metadados(f"YouTube Search: {query}", resultados_yt)
                
                if 'entries' not in info or len(info['entries']) == 0:
                    return None
                
                # Padrões indesejados (evitar)
                padroes_indesejados = [
                    'ao vivo', 'live', 'letra'
                    'demo', 'cover', 'remaster',
                    'lyric video'
                ]
                
                melhor_resultado = None
                melhor_pontuacao = -1
                todos_resultados = []
                
                for entry in info['entries']:
                    if not entry:
                        continue
                    
                    titulo = entry.get('title', '').lower()
                    pontuacao = 0
                    
                    # Penaliza resultados com padrões indesejados
                    for padrao in padroes_indesejados:
                        if padrao in titulo:
                            pontuacao -= 10
                    
                    # Bonus por ter palavras da query
                    palavras_query = query.lower().split()
                    for palavra in palavras_query:
                        if palavra in titulo:
                            pontuacao += 5
                    
                    # Bonus por ter "audio" ou ser mais curto (menos informações extras)
                    if 'audio' in titulo:
                        pontuacao += 3
                    
                    if len(titulo) < 60:
                        pontuacao += 2
                    
                    if info['entries'].index(entry) == 0 and pontuacao >= 0:
                        pontuacao += 5
                    
                    todos_resultados.append({
                        'titulo': entry.get('title', ''),
                        'pontuacao': pontuacao,
                        'url': entry.get('webpage_url', '')
                    })
                    
                    if pontuacao > melhor_pontuacao:
                        melhor_pontuacao = pontuacao
                        melhor_resultado = entry
                
                # LOG: Resultados com pontuação
                self.log_metadados(f"Resultados Classificados: {query}", todos_resultados)
                
                if melhor_resultado:
                    url = melhor_resultado.get('webpage_url') or melhor_resultado.get('original_url')
                    if url:
                        return url
                    else:
                        video_id = melhor_resultado.get('id')
                        if video_id:
                            return f"https://www.youtube.com/watch?v={video_id}"
                
                return None
                    
        except Exception as e:
            print(f"Erro na busca: {e}")
            return None

    def buscar_metadados_externos(self, artista, titulo):
        """Busca metadados precisos em APIs externas de música"""
        try:
            all_results = []
            
            # API 1: MusicBrainz (gratuita e abrangente)
            musicbrainz_url = f"https://musicbrainz.org/ws/2/recording/"
            params = {
                'query': f'artist:"{artista}" AND recording:"{titulo}"',
                'fmt': 'json',
                'limit': 5  # Busca mais resultados para análise
            }
            
            response = requests.get(musicbrainz_url, params=params, timeout=10)
            musicbrainz_results = []
            
            if response.status_code == 200:
                data = response.json()
                recordings = data.get('recordings', [])
                
                for i, recording in enumerate(recordings):
                    artista_correto = recording.get('artist-credit', [{}])[0].get('name', artista)
                    titulo_correto = recording.get('title', titulo)
                    
                    # Informações do release (álbum)
                    album_info = None
                    ano = None
                    track_number = None
                    
                    if recording.get('releases'):
                        release = recording['releases'][0]
                        album_info = release.get('title')
                        if release.get('date'):
                            ano = release['date'][:4]
                        
                        # Tenta obter número da faixa
                        for medium in release.get('media', []):
                            for track in medium.get('tracks', []):
                                if track.get('title', '').lower() == titulo.lower():
                                    track_number = track.get('position')
                                    break
                    
                    result = {
                        'fonte': 'MusicBrainz',
                        'posicao': i + 1,
                        'artista': artista_correto,
                        'titulo': titulo_correto,
                        'album': album_info,
                        'ano': ano,
                        'track_number': track_number,
                        'score': recording.get('score', 0)
                    }
                    musicbrainz_results.append(result)
                    all_results.append(result)
            
            # LOG: Resultados do MusicBrainz
            self.log_metadados(f"MusicBrainz: {artista} - {titulo}", musicbrainz_results)
            
            # Escolhe o melhor resultado (maior score)
            if musicbrainz_results:
                melhor_resultado = max(musicbrainz_results, key=lambda x: x.get('score', 0))
                melhor_resultado['todos_resultados'] = musicbrainz_results
                return melhor_resultado
            
            return None
            
        except Exception as e:
            print(f"Erro ao buscar metadados externos: {e}")
            self.log_metadados(f"ERRO MusicBrainz: {artista} - {titulo}", str(e))
            return None
    
    def extrair_artista_titulo_do_query(self, query):
        """Tenta extrair artista e título da query de busca"""
        # LOG: Query original
        self.log_metadados("Query Original", {"input": query})
        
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
                
                # LOG: Parser de query
                self.log_metadados("Parser de Query", {
                    'padrao': padrao,
                    'artista_extraido': artista,
                    'titulo_extraido': titulo
                })
                
                return artista, titulo
        
        # Se não encontrar padrão, assume que é apenas o título
        self.log_metadados("Parser de Query", {
            'resultado': 'Apenas título detectado',
            'titulo': query
        })
        
        return None, query
    
    def extrair_metadados_avancados(self, url, query_original=None):
        """Extrai metadados avançados com consulta a APIs externas"""
        try:
            opcoes_info = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(opcoes_info) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # LOG: Metadados brutos do YouTube
                youtube_metadata = {
                    'titulo_original': info.get('title', ''),
                    'artista_youtube': info.get('artist', ''),
                    'uploader': info.get('uploader', ''),
                    'upload_date': info.get('upload_date', ''),
                    'duration': info.get('duration', ''),
                    'view_count': info.get('view_count', '')
                }
                self.log_metadados("Metadados Brutos YouTube", youtube_metadata)
                
                titulo_original = info.get('title', '')
                artista_youtube = info.get('artist') or info.get('uploader', 'Desconhecido')
                
                # Tenta extrair artista e título da query original
                artista_query, titulo_query = self.extrair_artista_titulo_do_query(query_original) if query_original else (None, None)
                
                # Prioridade: Query > YouTube metadata
                artista = artista_query or artista_youtube
                titulo_base = titulo_query or self.limpar_e_parse_nome_musica(titulo_original)
                
                # LOG: Antes da consulta externa
                self.log_metadados("Antes da Consulta Externa", {
                    'artista_final': artista,
                    'titulo_base': titulo_base,
                    'artista_query': artista_query,
                    'titulo_query': titulo_query,
                    'artista_youtube': artista_youtube
                })
                
                # Busca metadados precisos em APIs externas
                metadados_externos = None
                if artista and titulo_base:
                    self.lbl_passo.config(text="Consultando banco de dados de música...")
                    self.janela.update_idletasks()
                    
                    metadados_externos = self.buscar_metadados_externos(artista, titulo_base)
                
                # LOG: Resultados das APIs externas
                if metadados_externos:
                    self.log_metadados("Resultado Escolhido APIs", metadados_externos)
                else:
                    self.log_metadados("APIs Externas", "Nenhum resultado encontrado")
                
                # Usa metadados externos se disponíveis, senão usa do YouTube
                if metadados_externos:
                    artista_final = metadados_externos['artista']
                    titulo_final = metadados_externos['titulo']
                    album_final = metadados_externos['album']
                    ano_final = metadados_externos['ano']
                    track_number_final = metadados_externos['track_number']
                    fonte = metadados_externos['fonte']
                else:
                    artista_final = artista
                    titulo_final = titulo_base
                    album_final = None
                    ano_final = info.get('upload_date', '')[:4] if info.get('upload_date') else None
                    track_number_final = None
                    fonte = 'YouTube'
                
                # Limpa nomes para arquivo
                def limpar_nome_arquivo(texto):
                    if not texto:
                        return texto
                    caracteres_invalidos = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
                    for char in caracteres_invalidos:
                        texto = texto.replace(char, '')
                    return texto.strip()
                
                artista_limpo = limpar_nome_arquivo(artista_final)
                titulo_limpo = limpar_nome_arquivo(titulo_final)
                album_limpo = limpar_nome_arquivo(album_final) if album_final else None
                
                # Formato do nome do arquivo: Artista [Ano] Album - Numero Faixa
                nome_arquivo = artista_limpo
                if ano_final:
                    nome_arquivo += f" [{ano_final}]"
                if album_limpo:
                    nome_arquivo += f" {album_limpo}"
                if track_number_final:
                    nome_arquivo += f" - {track_number_final:02d}"
                nome_arquivo += f" {titulo_limpo}"
                
                metadados = {
                    'artista': artista_limpo,
                    'titulo': titulo_limpo,
                    'album': album_limpo,
                    'ano': ano_final,
                    'track_number': track_number_final,
                    'genero': 'Pop',
                    'nome_arquivo': nome_arquivo,
                    'titulo_original': titulo_original,
                    'fonte_metadados': fonte
                }
                
                # LOG: Metadados finais
                self.log_metadados("Metadados Finais Escolhidos", metadados)
                
                print(f"Metadados obtidos via {fonte}: {artista_limpo} - {titulo_limpo}")
                return metadados
                    
        except Exception as e:
            print(f"Erro ao extrair metadados: {e}")
            self.log_metadados("ERRO Extração Metadados", str(e))
            return None
    
    def adicionar_metadados_mp3(self, arquivo_mp3, metadados):
        """Adiciona metadados ID3 ao arquivo MP3"""
        try:
            audio = MP3(arquivo_mp3, ID3=ID3)
            
            try:
                audio.add_tags()
            except:
                pass
            
            if metadados['artista']:
                audio.tags.add(TPE1(encoding=3, text=metadados['artista']))
            
            if metadados['titulo']:
                audio.tags.add(TIT2(encoding=3, text=metadados['titulo']))
            
            if metadados['album']:
                audio.tags.add(TALB(encoding=3, text=metadados['album']))
            
            if metadados['ano']:
                audio.tags.add(TYER(encoding=3, text=metadados['ano']))
            
            if metadados['track_number']:
                audio.tags.add(TRCK(encoding=3, text=str(metadados['track_number'])))
            
            if metadados['genero']:
                audio.tags.add(TCON(encoding=3, text=metadados['genero']))
            
            audio.save()
            return True
            
        except Exception as e:
            print(f"Erro ao adicionar metadados: {e}")
            return False
    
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
            self.lbl_passo.config(text="Convertendo e adicionando metadados...")
            self.progresso['value'] = 100
            self.janela.update_idletasks()
    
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