import tkinter as tk
from PIL import Image, ImageTk
import random
import time
import os

ANCHO, ALTO = 800, 400

ventana = tk.Tk()
ventana.title("Capibara Runner")

canvas = tk.Canvas(ventana, width=ANCHO, height=ALTO)
canvas.pack()

# Cargar imágenes
fondo_dia_img_raw = Image.open("fondo.png").resize((ANCHO, ALTO))
capibara_img = ImageTk.PhotoImage(Image.open("capibara.png").resize((80, 80)))
charco_img = ImageTk.PhotoImage(Image.open("charco.png").resize((90, 40)))
gaviota_img = ImageTk.PhotoImage(Image.open("gaviota.png").resize((60, 40)))

# Variables globales
capibara = None
charcos = []
gaviotas = []
en_el_aire = False
vel_salto = 0
puntos = 0
record = 0
jugando = False
texto_puntos = None
charco_delay = 3000
ultimo_obstaculo = 0
puntos_salto = set()

# Fondo animado
fondo1 = None
fondo2 = None
fondo_x = 0

# Velocidad
velocidad_juego = 5
PUNTOS_PARA_DIFICULTAD = 5

# Fondo único
fondo_img = ImageTk.PhotoImage(fondo_dia_img_raw)
fondo2_img = ImageTk.PhotoImage(fondo_dia_img_raw)

# Leer récord si existe
if os.path.exists("record.txt"):
    with open("record.txt", "r") as f:
        record = int(f.read())

# Menú
menu_frame = tk.Frame(ventana, bg="#CDF")
menu_frame.place(relwidth=1, relheight=1)

titulo = tk.Label(menu_frame, text="🐾 Capibara Runner 🐾", font=("Comic Sans MS", 30), bg="#CDF", fg="#2C4")
titulo.pack(pady=40)

record_label = tk.Label(menu_frame, text=f"Récord: {record}", font=("Arial", 18), bg="#CDF", fg="#333")
record_label.pack(pady=10)

btn_inicio = tk.Button(menu_frame, text="Iniciar Juego", font=("Arial", 18), command=lambda: iniciar_juego(), bg="#2C4", fg="white", padx=20, pady=10)
btn_inicio.pack()

def colision(obj1, obj2, margen=10):
    if not obj1 or not obj2:
        return False
    x1, y1 = canvas.coords(obj1)
    x2, y2 = canvas.coords(obj2)
    return abs(x1 - x2) < 40 - margen and abs(y1 - y2) < 40 - margen

def saltar(event=None):
    global en_el_aire, vel_salto
    if jugando and not en_el_aire:
        en_el_aire = True
        vel_salto = -15

def iniciar_juego():
    global capibara, en_el_aire, vel_salto, puntos, jugando
    global charcos, gaviotas, charco_delay, ultimo_obstaculo
    global texto_puntos, puntos_salto, fondo1, fondo2, fondo_x, velocidad_juego

    canvas.delete("all")
    menu_frame.place_forget()
    ventana.bind("<space>", saltar)
    ventana.bind("<Return>", reiniciar_juego)

    jugando = True
    en_el_aire = False
    vel_salto = 0
    puntos = 0
    puntos_salto = set()
    charcos = []
    gaviotas = []
    charco_delay = 3000
    ultimo_obstaculo = int(time.time() * 1000)
    velocidad_juego = 5
    fondo_x = 0

    fondo1 = canvas.create_image(0, 0, anchor='nw', image=fondo_img)
    fondo2 = canvas.create_image(ANCHO, 0, anchor='nw', image=fondo2_img)

    capibara = canvas.create_image(100, ALTO - 40, image=capibara_img)
    texto_puntos = canvas.create_text(10, 10, anchor='nw', font=('Arial', 16), fill='white', text="Puntos: 0")

    mover()

def reiniciar_juego(event=None):
    if not jugando:
        iniciar_juego()

def volver_al_menu():
    global record
    if puntos > record:
        record = puntos
        with open("record.txt", "w") as f:
            f.write(str(record))
    record_label.config(text=f"Récord: {record}")
    menu_frame.place(relwidth=1, relheight=1)

def game_over():
    global jugando
    jugando = False
    canvas.create_text(ANCHO//2, ALTO//2, text="¡Perdiste!", font=("Arial", 24), fill="red")
    ventana.after(1500, volver_al_menu)

def mover():
    global vel_salto, en_el_aire, puntos, charco_delay, ultimo_obstaculo
    global velocidad_juego, fondo_x

    if not jugando:
        return

    ahora = int(time.time() * 1000)

    # Mover fondo
    fondo_x -= velocidad_juego
    if fondo_x <= -ANCHO:
        fondo_x = 0
    canvas.coords(fondo1, fondo_x, 0)
    canvas.coords(fondo2, fondo_x + ANCHO, 0)

    # Saltar
    if en_el_aire:
        canvas.move(capibara, 0, vel_salto)
        vel_salto += 1
        _, y = canvas.coords(capibara)
        if y >= ALTO - 40:
            canvas.coords(capibara, 100, ALTO - 40)
            en_el_aire = False

    # Mover charcos
    for c in charcos[:]:
        canvas.move(c, -velocidad_juego, 0)
        x, _ = canvas.coords(c)
        if x < -50:
            canvas.delete(c)
            charcos.remove(c)
        elif colision(capibara, c):
            game_over()
            return
        elif x < 100 and c not in puntos_salto and en_el_aire:
            puntos += 1
            puntos_salto.add(c)

    # Mover gaviotas
    for g in gaviotas[:]:
        canvas.move(g, -velocidad_juego, 0)
        x, _ = canvas.coords(g)
        if x < -50:
            canvas.delete(g)
            gaviotas.remove(g)
        elif colision(capibara, g):
            game_over()
            return

    # Actualizar puntos
    canvas.itemconfigure(texto_puntos, text=f"Puntos: {puntos}")

    # Generar obstáculos
    if ahora - ultimo_obstaculo > charco_delay:
        nuevo_charco = canvas.create_image(ANCHO + 50, ALTO - 25, image=charco_img)
        nueva_gaviota = canvas.create_image(ANCHO + 180, ALTO - 120, image=gaviota_img)
        charcos.append(nuevo_charco)
        gaviotas.append(nueva_gaviota)
        ultimo_obstaculo = ahora

        # Aumentar dificultad
        if puntos > 0 and puntos % PUNTOS_PARA_DIFICULTAD == 0:
            if charco_delay > 1000:
                charco_delay -= 150
            velocidad_juego += 1

    canvas.after(30, mover)

ventana.mainloop()
