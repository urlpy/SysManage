import tkinter as tk
from tkinter import ttk, messagebox
from .ventana_madre import BaseWindow


def gradient(canvas, color1, color2):
    canvas.update()
    width = canvas.winfo_width()
    height = canvas.winfo_height()
    r1, g1, b1 = canvas.winfo_rgb(color1)
    r2, g2, b2 = canvas.winfo_rgb(color2)
    r_ratio = (r2 - r1) / height
    g_ratio = (g2 - g1) / height
    b_ratio = (b2 - b1) / height

    for i in range(height):
        nr = int(r1 + (r_ratio * i))
        ng = int(g1 + (g_ratio * i))
        nb = int(b1 + (b_ratio * i))
        color = f'#{nr//256:02x}{ng//256:02x}{nb//256:02x}'
        canvas.create_line(0, i, width, i, fill=color)


class LoginWindow(BaseWindow):
    '''
    Ventana de login que solicita usuario y contraseña.
    Llama a una función externa on_login al enviar los datos.
    '''
    def __init__(self, on_login, title='SysManage'):
        super().__init__(title)
        self.on_login = on_login
        self.ancho_ventana = 450
        self.alto_ventana = 700
        self.geometry(f'{self.ancho_ventana}x{self.alto_ventana}')

        self.canvas = tk.Canvas(self, width=self.ancho_ventana, height=self.alto_ventana)
        self.canvas.pack(fill='both', expand=True)
        self.after(50, lambda: gradient(self.canvas, '#FADBF1', '#B6E6FC'))

        ancho_pantalla = self.winfo_screenwidth()
        alto_pantalla = self.winfo_screenheight()
        x = (ancho_pantalla // 2) - (self.ancho_ventana // 2)
        y = (alto_pantalla // 2) - (self.alto_ventana // 2)
        self.geometry(f'{self.ancho_ventana}x{self.alto_ventana}+{x}+{y}')
        self.attributes('-topmost', True)

        self.marco_login = tk.Frame(
            self.canvas,
            bd=2,
            bg='#FFFFFF',
            relief='groove',
            highlightbackground='#4A90E2',
            highlightcolor='#4A90E2',
            highlightthickness=3
        )
        self.canvas.create_window(self.ancho_ventana//2, self.alto_ventana//2, window=self.marco_login, anchor='center')

        tk.Label(self.marco_login, text='🔐 SysManage', bg='#FFFFFF', font=('Segoe UI', 18, 'bold'), fg='#4A90E2').grid(row=0, columnspan=2, pady=(40,20))
        tk.Label(self.marco_login, text='Usuario:', bg='#FFFFFF', fg='#3D3D3D', font=('Segoe UI',12)).grid(row=1, column=0, padx=15, pady=(0,15))
        self.usuario_entry = ttk.Entry(self.marco_login, width=25)
        self.usuario_entry.grid(row=1, column=1, padx=15, pady=(0,15))

        tk.Label(self.marco_login, text='Contraseña:', bg='#FFFFFF', fg='#3D3D3D', font=('Segoe UI',12)).grid(row=2, column=0, padx=15, pady=(0,15))
        self.password_entry = ttk.Entry(self.marco_login, width=25, show='*')
        self.password_entry.grid(row=2, column=1, padx=15, pady=(0,15))

        self.usuario_entry.bind('<Return>', self.focus_password)
        self.password_entry.bind('<Return>', self.enviar_verificador)
        self.bind('<Escape>', self.salir)

        self.ver_password = tk.BooleanVar()
        ttk.Checkbutton(self.marco_login, text='Mostrar contraseña', variable=self.ver_password, command=self.mostrar_password).grid(row=3, columnspan=2, pady=(0,15), sticky='w', padx=10)

        style = ttk.Style()
        style.configure('TButton', font=('Segoe UI',12,'bold'), padding=10, background='#4A90E2', foreground='black')
        ttk.Button(self.marco_login, text='Login', style='TButton', command=self.enviar_verificador).grid(row=4, columnspan=2, pady=(0,40), padx=20, sticky='ew')
        self.usuario_entry.focus_set()

    def enviar_verificador(self, event=None):
        try:
            usuario = self.usuario_entry.get().strip()
            password = self.password_entry.get().strip()

            validaciones = [
                (not usuario and not password, 'Debes ingresar usuario y contraseña'),
                (not usuario, 'Debes ingresar el usuario'),
                (not password, 'Debes ingresar la contraseña')
            ]

            for condicion, mensaje in validaciones:
                if condicion:
                    messagebox.showwarning('Campo requerido', mensaje)
                    return

            if self.on_login:
                self.on_login(usuario, password)

        except Exception as e:
            messagebox.showerror('Error', f'Error al iniciar login correctamente')

    def mostrar_password(self):
        if self.ver_password.get():
            self.password_entry.config(show='')
        else:
            self.password_entry.config(show='*')

    def focus_password(self, event=None):
        self.password_entry.focus_set()

    def salir(self, event=None):
        if messagebox.askyesno('Salir','¿Seguro que quieres salir?'):
            self.destroy()