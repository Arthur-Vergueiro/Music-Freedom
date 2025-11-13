import yt_dlp

def baixar_video(url, nome_arquivo):
    opcoes = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': f'{nome_arquivo}.mp4',
        'merge_output_format': 'mp4',
    }
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        ydl.download([url])

url = input("Cole o link do YouTube: ")
nome = input("Digite o nome do arquivo: ")
baixar_video(url, nome)
print("Download concluído!")