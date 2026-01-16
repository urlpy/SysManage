from .ventana_madre import BaseWindow
import tkinter as tk
from .home import Home
from .productos import Productos
from .existencias import Existencias
from .movimientos import Movimientos


class SysManageWindow(BaseWindow):
    '''
    Ventana principal del sistema SysManage.

    Muestra un menú lateral con botones para navegar entre secciones:
    Home, Productos, Existencias y Movimientos.
    Cada botón carga el contenido correspondiente en el área central.
    También muestra información del usuario en la parte superior.
    '''

    def __init__(self, usuario, title='SysManage'):
        super().__init__()
        self.usuario = usuario
        self.title(title)
        self.state('zoomed')

        self.marco_botones = tk.Frame(self, bg='#7AA7FF', width=220)
        self.marco_botones.pack(side='left', fill='y')

        tk.Label(
            self.marco_botones,
            text='SysManage',
            bg='#7AA7FF',
            fg='white',
            font=('Arial Black', 16, 'italic')
        ).pack(pady=30)

        for texto, comando in (
            ('Home', self.mostrar_home),
            ('Productos', self.mostrar_productos),
            ('Existencias', self.mostrar_existencias),
            ('Movimientos', self.mostrar_movimientos)
        ):
            tk.Button(
                self.marco_botones,
                text=texto,
                command=comando,
                bg='#7AA7FF',
                fg='white',
                activebackground='#A4C9FF',
                bd=0,
                font=('Segoe UI', 11),
                pady=12
            ).pack(fill='x')

        self.marco_info = tk.Frame(self, bg='#A4C9FF', height=45)
        self.marco_info.pack(side='top', fill='x')

        self.seccion = tk.Label(
            self.marco_info,
            text='Home',
            bg='#A4C9FF',
            fg='#2A2A2A',
            font=('Segoe UI', 12, 'bold')
        )
        self.seccion.pack(side='left', padx=15)

        self.usuario = tk.Label(
            self.marco_info,
            text=f'{usuario}',
            bg='#A4C9FF',
            fg='#2A2A2A',
            font=('Segoe UI', 11)
        )
        self.usuario.pack(side='right', padx=15)

        self.marco_contenido = tk.Frame(self, bg='#F7FAFF')
        self.marco_contenido.pack(expand=True, fill='both')

        self.mostrar_home()

    def limpiar_contenido(self):
        for widget in self.marco_contenido.winfo_children():
            widget.destroy()

    def mostrar_home(self):
        self.limpiar_contenido()
        self.seccion.config(text='Home')
        Home(self.marco_contenido)

    def mostrar_productos(self):
        self.limpiar_contenido()
        self.seccion.config(text='Productos')
        Productos(self.marco_contenido)

    def mostrar_existencias(self):
        self.limpiar_contenido()
        self.seccion.config(text='Existencias')
        Existencias(self.marco_contenido)

    def mostrar_movimientos(self):
        self.limpiar_contenido()
        self.seccion.config(text='Movimientos')
        Movimientos(self.marco_contenido)