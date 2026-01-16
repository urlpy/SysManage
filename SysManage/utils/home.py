import tkinter as tk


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


class Home:
    '''
    Clase Home

    Muestra una pantalla de inicio con un mensaje
    de bienvenida centrado en la ventana.
    '''
    def __init__(self, parent):
        parent.update()
        self.canvas = tk.Canvas(parent, width=parent.winfo_width(), height=parent.winfo_height(), highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        gradient(self.canvas, '#F7FAFF', '#B6E6FC')

        self.frame = tk.Frame(self.canvas, bg='#FFFFFF', bd=2, relief='groove')
        self.canvas.create_window(parent.winfo_width()//2, parent.winfo_height()//2, window=self.frame, anchor='center')

        tk.Label(
            self.frame,
            text='Bienvenido a SysManage',
            bg='#FFFFFF',
            fg='#3D3D3D',
            font=('Segoe UI', 32, 'bold')
        ).pack(pady=(40, 10))

        tk.Label(
            self.frame,
            text='Tu sistema de gestión eficiente',
            bg='#FFFFFF',
            fg='#4A90E2',
            font=('Segoe UI', 16)
        ).pack(pady=(0, 40))