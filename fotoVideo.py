#pyinstaller "fotoVideo".py --name "FotoVideo" --onefile --windowed --icon="AFR.ico"

import cv2
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

def selecionar_pasta_fotos():
    caminho = filedialog.askdirectory(title="Selecione a pasta com as fotos")
    if caminho:
        var_pasta_fotos.set(caminho)

def selecionar_destino_video():
    caminho = filedialog.asksaveasfilename(
        title="Salvar vídeo como...",
        defaultextension=".mp4",
        filetypes=[("Vídeo MP4", "*.mp4")]
    )
    if caminho:
        var_destino_video.set(caminho)

def gerar_video():
    # Coleta os dados da interface
    pasta_fotos = var_pasta_fotos.get()
    destino_video = var_destino_video.get()
    
    try:
        tempo_por_foto = int(entry_tempo.get())
    except ValueError:
        messagebox.showerror("Erro", "Por favor, insira um número válido para o tempo.")
        return

    # Validações básicas
    if not pasta_fotos or not destino_video:
        messagebox.showwarning("Aviso", "Selecione as pastas de entrada e saída primeiro.")
        return

    fps = 20
    images = sorted([img for img in os.listdir(pasta_fotos) if img.endswith((".jpg", ".jpeg", ".png"))])

    if not images:
        messagebox.showerror("Erro", "Nenhuma imagem encontrada na pasta selecionada.")
        return

    try:
        # Configuração inicial da Barra de Progresso
        progress_bar['value'] = 0
        progress_bar['maximum'] = len(images)
        label_status.config(text="Status: Iniciando...", fg="blue")
        btn_gerar.config(state="disabled") # Desabilita o botão durante o processo
        root.update()

        # Pega dimensões da primeira imagem
        primeira_img = cv2.imread(os.path.join(pasta_fotos, images[0]))
        h, w, _ = primeira_img.shape

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video = cv2.VideoWriter(destino_video, fourcc, fps, (w, h))

        for i, image in enumerate(images):
            # Atualiza Status e Barra
            label_status.config(text=f"Processando imagem {i+1} de {len(images)}...")
            progress_bar['value'] = i + 1
            root.update() # Força a interface a atualizar a barra

            img_path = os.path.join(pasta_fotos, image)
            frame = cv2.imread(img_path)
            
            if frame is None: continue
            
            frame_resized = cv2.resize(frame, (w, h))

            for _ in range(fps * tempo_por_foto):
                video.write(frame_resized)

        video.release()
        label_status.config(text="Status: Concluído!", fg="green")
        messagebox.showinfo("Sucesso", f"Vídeo criado com sucesso!")

    except Exception as e:
        messagebox.showerror("Erro Crítico", f"Ocorreu um erro: {e}")
        label_status.config(text="Status: Erro no processamento", fg="red")
    
    finally:
        btn_gerar.config(state="normal")

# --- Configuração da Janela Principal ---
root = tk.Tk()
root.title("ALTH  -  Foto->Vídeo")
root.geometry("400x340")
root.resizable(True, True)

var_pasta_fotos = tk.StringVar()
var_destino_video = tk.StringVar()

# --- Layout ---
tk.Label(root, text="Foto para Video", font=("Arial", 14, "bold")).pack(pady=10)

# Seleção de Fotos
frame_fotos = tk.Frame(root)
frame_fotos.pack(fill="x", padx=20, pady=5)
tk.Entry(frame_fotos, textvariable=var_pasta_fotos, width=40).pack(side="left", padx=5)
tk.Button(frame_fotos, text="Pasta de Fotos", command=selecionar_pasta_fotos).pack(side="right")

# Seleção de Destino
frame_video = tk.Frame(root)
frame_video.pack(fill="x", padx=20, pady=5)
tk.Entry(frame_video, textvariable=var_destino_video, width=40).pack(side="left", padx=5)
tk.Button(frame_video, text="Local de Saída", command=selecionar_destino_video).pack(side="right")

# Tempo por foto
frame_tempo = tk.Frame(root)
frame_tempo.pack(pady=15)
tk.Label(frame_tempo, text="Tempo por foto (segundos):").pack(side="left")
entry_tempo = tk.Entry(frame_tempo, width=5)
entry_tempo.insert(0, "3")
entry_tempo.pack(side="left", padx=10)

# Barra de Progresso (ttk)
tk.Label(root, text="Progresso da Criação:").pack(pady=(10, 0))
progress_bar = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate")
progress_bar.pack(pady=10)

# Botão Gerar
btn_gerar = tk.Button(root, text="GERAR VÍDEO", command=gerar_video, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), height=2, width=20)
btn_gerar.pack(pady=10)

# Status
label_status = tk.Label(root, text="Status: Aguardando...", fg="gray")
label_status.pack()

root.mainloop()
