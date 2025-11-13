import yt_dlp

def baixar_musica(url, nome_arquivo):
    opcoes = {
        'format': 'bestaudio/best',
        'outtmpl': f'{nome_arquivo}.mp3',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        ydl.download([url])


url = input("Cole o link do YouTube ")
nome = input("Digite o nome do arquivo ")
baixar_musica(url, nome)
print("Download concluido")
