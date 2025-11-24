import tkinter as tk
from tkinter import ttk, messagebox
import json
import pygame
import threading
import random

class Login:
    def __init__(self):
        self.usuarios = self.cargar_usuarios()

    def cargar_usuarios(self):
        try:
            with open('usuarios.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"profesor": "1234"}

    def guardar_usuarios(self):
        with open('usuarios.json', 'w') as f:
            json.dump(self.usuarios, f, indent=4)

    def registrar_usuario(self, usuario, contrasena, tipo="profesor"):
        if usuario in self.usuarios:
            return False
        self.usuarios[usuario] = contrasena
        self.guardar_usuarios()
        return True

    def validar_login(self, usuario, contrasena, tipo="profesor"):
        return usuario in self.usuarios and self.usuarios[usuario] == contrasena

class RegistroNotas:
    def __init__(self):
        self.notas = self.cargar_notas()

    def cargar_notas(self):
        try:
            with open('notas.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def guardar_notas(self):
        with open('notas.json', 'w') as f:
            json.dump(self.notas, f, indent=4)

    def calcular_promedio(self, ec, ep, ef):
        return (ec * 0.10) + (ep * 0.40) + (ef * 0.50)

    def agregar_o_modificar_nota(self, nombre, curso, ec, ep, ef):
        promedio = self.calcular_promedio(ec, ep, ef)
        if nombre not in self.notas:
            self.notas[nombre] = {}
        self.notas[nombre][curso] = {'EC': ec, 'EP': ep, 'EF': ef, 'Promedio': promedio}
        self.guardar_notas()

    def eliminar_nota(self, nombre):
        if nombre in self.notas:
            del self.notas[nombre]
            self.guardar_notas()
            return True
        return False

    def sumar_punto_extra(self, nombre):
        if nombre in self.notas:
            for curso, datos in self.notas[nombre].items():
                nuevo_prom = min(datos['Promedio'] + 1, 20)
                self.notas[nombre][curso]['Promedio'] = nuevo_prom
            self.guardar_notas()
class SistemaNotasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔥 Portal Escolar - Notas y Desafíos 🔥")
        self.root.geometry("700x700")
        self.login = Login()
        self.registro = RegistroNotas()
        self.modo_oscuro = False
        self.usuario_actual = None

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.configurar_estilos()
        self.frame_login()

    def configurar_estilos(self):
        fondo = "#fff3e0" if not self.modo_oscuro else "#3e2723"
        texto = "#000000" if not self.modo_oscuro else "#ffffff"
        entrada = "#ffe0b2" if not self.modo_oscuro else "#4e342e"
        boton_bg = "#fb8c00"
        boton_fg = "#fffde7"

        self.root.configure(bg=fondo)
        self.style.configure("TLabel", background=fondo, foreground=texto, font=("Segoe UI", 11))
        self.style.configure("TEntry", fieldbackground=entrada, foreground=texto, font=("Segoe UI", 11))
        self.style.configure("TButton", background=boton_bg, foreground=boton_fg, font=("Segoe UI", 11, "bold"), padding=6)
        self.style.map("TButton",
                       background=[("active", "#ef6c00")],
                       foreground=[("active", "#ffffff")])

    def cambiar_modo(self):
        self.modo_oscuro = not self.modo_oscuro
        self.configurar_estilos()
        if self.usuario_actual is None:
            self.frame_login()
        elif self.usuario_actual == "profesor":
            self.menu_profesor()
        else:
            self.menu_estudiante(self.usuario_actual)

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def boton_modo(self):
        boton = ttk.Button(self.root, text="🌙 Modo Oscuro" if not self.modo_oscuro else "☀️ Modo Claro", command=self.cambiar_modo)
        boton.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)
    def frame_login(self):
        self.clear_window()
        self.usuario_actual = None

        ttk.Label(self.root, text="🔥 Portal Escolar - Notas y Desafíos 🔥", font=("Segoe UI", 20, "bold")).pack(pady=20)
        self.boton_modo()
        ttk.Label(self.root, text="📚", font=("Segoe UI", 50)).pack(pady=10)

        frame_botones = ttk.Frame(self.root)
        frame_botones.pack(pady=20)

        ttk.Button(frame_botones, text="👨‍🏫 Login Profesor", width=30, command=self.login_profesor).pack(pady=10)
        ttk.Button(frame_botones, text="🧑‍🎓 Login Estudiante", width=30, command=self.login_estudiante).pack(pady=10)
        ttk.Button(frame_botones, text="📝 Registrar Nuevo Usuario", width=30, command=self.registrar_usuario).pack(pady=10)

    def login_profesor(self):
        self.clear_window()
        ttk.Label(self.root, text="Login Profesor", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Ingresar", command=lambda: self.validar_login("profesor")).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def login_estudiante(self):
        self.clear_window()
        ttk.Label(self.root, text="Login Estudiante", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Ingresar", command=lambda: self.validar_login("estudiante")).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def registrar_usuario(self):
        self.clear_window()
        ttk.Label(self.root, text="Registrar Nuevo Usuario", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Nombre de Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Registrar", command=self.guardar_usuario).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def crear_entrada(self, texto, mostrar=None):
        ttk.Label(self.root, text=texto).pack()
        entrada = ttk.Entry(self.root, show=mostrar) if mostrar else ttk.Entry(self.root)
        entrada.pack(pady=5)
        return entrada
    def guardar_usuario(self):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()
        if self.login.registrar_usuario(usuario, contrasena):
            messagebox.showinfo("Éxito", "Usuario registrado exitosamente")
            self.frame_login()
        else:
            messagebox.showerror("Error", "El usuario ya existe")

    def validar_login(self, tipo):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()
        if self.login.validar_login(usuario, contrasena, tipo):
            self.usuario_actual = usuario if tipo == "estudiante" else "profesor"
            if tipo == "profesor":
                self.menu_profesor()
            else:
                self.menu_estudiante(usuario)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            self.frame_login()

    def menu_profesor(self):
        self.clear_window()
        self.usuario_actual = "profesor"
        ttk.Label(self.root, text="📘 Menú del Profesor", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        ttk.Button(self.root, text="Agregar/Modificar Nota", width=30, command=self.formulario_nota).pack(pady=5)
        ttk.Button(self.root, text="Ver Notas", width=30, command=self.ver_notas).pack(pady=5)
        ttk.Button(self.root, text="Eliminar Nota", width=30, command=self.eliminar_nota).pack(pady=5)
        ttk.Button(self.root, text="Ver Todos los Estudiantes", width=30, command=self.ver_todos).pack(pady=5)
        ttk.Button(self.root, text="🏠 Volver al Menú Principal", width=30, command=self.frame_login).pack(pady=5)
        ttk.Button(self.root, text="Salir", width=30, command=self.root.quit).pack(pady=20)
    def menu_estudiante(self, estudiante):
        self.clear_window()
        self.usuario_actual = estudiante
        ttk.Label(self.root, text=f"📖 Notas de {estudiante}", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()

        if estudiante in self.registro.notas:
            for curso, datos in self.registro.notas[estudiante].items():
                info = f"Curso: {curso} | EC={datos['EC']}, EP={datos['EP']}, EF={datos['EF']}, Prom={datos['Promedio']:.2f}"
                ttk.Label(self.root, text=info).pack(pady=5)
        else:
            ttk.Label(self.root, text="No tienes notas registradas").pack()

        ttk.Button(self.root, text="🚗 Desafío: Carrera", command=self.iniciar_juego_carrera).pack(pady=10)
        ttk.Button(self.root, text="🧩 Desafío: Tetris", command=self.iniciar_juego_tetris).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack(pady=20)

    def formulario_nota(self):
        self.clear_window()
        ttk.Label(self.root, text="Registrar Nota", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        campos = ["Nombre", "Curso", "EC (10%)", "EP (40%)", "EF (50%)"]
        self.entries = {}
        for campo in campos:
            self.entries[campo] = self.crear_entrada(campo)

        ttk.Button(self.root, text="Guardar", command=self.guardar_nota).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack()
    def iniciar_juego_carrera(self):
        threading.Thread(target=self.juego_carrera, daemon=True).start()

    def juego_carrera(self):
        pygame.init()
        ancho, alto = 600, 400
        pantalla = pygame.display.set_mode((ancho, alto))
        pygame.display.set_caption("Minijuego de Carrera")

        reloj = pygame.time.Clock()
        fuente = pygame.font.SysFont("Arial", 24)

        BLANCO = (255, 255, 255)
        NEGRO = (0, 0, 0)
        ROJO = (255, 0, 0)
        VERDE = (0, 255, 0)

        coche = pygame.Rect(50, alto//2 - 25, 50, 50)
        velocidad = 5
        puntos = 0
        meta_puntos = 50
        jugando = True

        # Obstáculos más separados
        obstaculos = [pygame.Rect(600 + i*300, alto//2 - 25, 50, 50) for i in range(5)]
        velocidad_obstaculos = 5

        while jugando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    jugando = False

            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_UP] and coche.top > 0:
                coche.y -= velocidad
            if teclas[pygame.K_DOWN] and coche.bottom < alto:
                coche.y += velocidad

            for obstaculo in obstaculos:
                obstaculo.x -= velocidad_obstaculos
                if obstaculo.right < 0:
                    obstaculo.x = ancho + 300
                    puntos += 10

            if any(coche.colliderect(obst) for obst in obstaculos):
                jugando = False

            if puntos >= meta_puntos:
                jugando = False
                self.registro.sumar_punto_extra(self.usuario_actual)
                messagebox.showinfo("¡Felicidades!", "Has ganado la carrera! Se sumó 1 punto extra a tus notas.")
                self.menu_estudiante(self.usuario_actual)

            pantalla.fill(NEGRO)
            pygame.draw.rect(pantalla, VERDE, coche)
            for obstaculo in obstaculos:
                pygame.draw.rect(pantalla, ROJO, obstaculo)

            texto_puntos = fuente.render(f"Puntos: {puntos}", True, BLANCO)
            pantalla.blit(texto_puntos, (10, 10))

            pygame.display.flip()
            reloj.tick(30)

        if puntos < meta_puntos:
            messagebox.showinfo("Perdiste", "Has chocado. Intenta de nuevo.")
            self.menu_estudiante(self.usuario_actual)

        pygame.quit()
    def iniciar_juego_tetris(self):
        threading.Thread(target=self.juego_tetris, daemon=True).start()

    def juego_tetris(self):
        pygame.init()
        ancho, alto = 300, 600
        pantalla = pygame.display.set_mode((ancho, alto))
        pygame.display.set_caption("Mini Tetris")

        reloj = pygame.time.Clock()
        fuente = pygame.font.SysFont("Arial", 24)

        GRIS = (50, 50, 50)
        AZUL = (0, 0, 255)
        NEGRO = (0, 0, 0)
        ROJO = (200, 0, 0)

        tamano_bloque = 30
        columnas = ancho // tamano_bloque
        filas = alto // tamano_bloque

        def nuevo_bloque():
            x = random.randint(0, columnas - 1)
            return pygame.Rect(x * tamano_bloque, 0, tamano_bloque, tamano_bloque)

        bloque = nuevo_bloque()
        bloques_fijos = []
        velocidad = 5
        puntos = 0
        meta_puntos = 100
        caida_contador = 0

        ejecutando = True
        while ejecutando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    ejecutando = False

            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_LEFT] and bloque.left > 0:
                bloque.x -= tamano_bloque
            if teclas[pygame.K_RIGHT] and bloque.right < ancho:
                bloque.x += tamano_bloque

            caida_contador += 1
            if caida_contador >= 10:
                bloque.y += tamano_bloque
                caida_contador = 0

            if bloque.y + tamano_bloque >= alto or any(bloque.colliderect(b) for b in bloques_fijos):
                bloque.y -= tamano_bloque
                bloques_fijos.append(bloque)
                bloque = nuevo_bloque()
                puntos += 10

            if puntos >= meta_puntos:
                self.registro.sumar_punto_extra(self.usuario_actual)
                messagebox.showinfo("¡Felicidades!", "¡Ganaste el Tetris! Se sumó 1 punto extra a tus notas.")
                self.menu_estudiante(self.usuario_actual)
                break

            pantalla.fill(GRIS)
            for b in bloques_fijos:
                pygame.draw.rect(pantalla, ROJO, b)
            pygame.draw.rect(pantalla, AZUL, bloque)

            texto = fuente.render(f"Puntos: {puntos}", True, NEGRO)
            pantalla.blit(texto, (10, 10))

            pygame.display.flip()
            reloj.tick(30)

        pygame.quit()
if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaNotasApp(root)
    root.mainloop()