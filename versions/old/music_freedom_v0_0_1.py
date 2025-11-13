import yt_dlp
import tkinter as tk

def baixar():
    url = entrada_url.get()
    nome = entrada_nome.get()
    
    opcoes = {
        'format': 'bestaudio/best',
        'outtmpl': f'{nome}.mp3',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
            
        }],
        'outtmpl': r'C:\MusicasNCS\%(title)s.%(ext)s',

    }
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        ydl.download([url])
    lbl_status.config(text="Download concluído!")

# Janela
janela = tk.Tk()
janela.title("Music Freedom")
janela.geometry("300x125")

tk.Label(janela, text="URL do YouTube:").pack()
entrada_url = tk.Entry(janela, width=40)
entrada_url.pack()

tk.Label(janela, text="Renomear Arquivo:").pack()
entrada_nome = tk.Entry(janela, width=40)
entrada_nome.pack()

btn = tk.Button(janela, text="Download Music", command=baixar)
btn.pack(pady=10)

lbl_status = tk.Label(janela, text="")
lbl_status.pack()

janela.mainloop()
