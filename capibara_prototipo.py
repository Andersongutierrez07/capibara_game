import tkinter as tk
from PIL import Image, ImageTk

# Crear ventana principal
ventana = tk.Tk()
ventana.title("Capibara Runner")

# Crear lienzo
canvas = tk.Canvas(ventana, width=800, height=400)
canvas.pack()

# Cargar imágenes
capibara_img = ImageTk.PhotoImage(Image.open("capibara.png").resize((80, 80)))
charco_img = ImageTk.PhotoImage(Image.open("charco.png").resize((90, 40)))

# Crear personajes
capibara = canvas.create_image(100, 360, image=capibara_img)
charco = canvas.create_image(800, 360, image=charco_img)

# Función para saltar
def saltar(event):
    canvas.move(capibara, 0, -100)
    ventana.after(300, lambda: canvas.move(capibara, 0, 100))

ventana.bind("<space>", saltar)

ventana.mainloop()
