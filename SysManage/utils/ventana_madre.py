import tkinter as tk


class BaseWindow(tk.Tk):
    '''
    Ventana base.

    Es una clase sencilla que hereda de tk.Tk y crea
    una ventana principal con un título definido.
    Sirve como punto de partida para construir otras ventanas.
    '''

    def __init__(self, title='Ventana Base'):
        super().__init__()
        self.title(title)