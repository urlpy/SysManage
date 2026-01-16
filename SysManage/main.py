from utils.ventana_login import LoginWindow
from utils.ventana_principal import SysManageWindow
from utils.base_de_datos import Database
from tkinter import messagebox

db = Database(
    host='localhost',
    user='root',
    password='',
    database='La_hacienda'
)

def verificar_usuario(usuario, password):
    cursor = db.cursor()
    if not cursor:
        return False
    try:
        cursor.execute('SELECT 1 FROM usuarios WHERE usuario=%s AND password_us=%s', (usuario, password))
        return cursor.fetchone() is not None
    except Exception as e:
        messagebox.showerror('Base de datos', f'Error al consultar:\n{e}')
        return False
    finally:
        try:
            cursor.close()
        except:
            pass

def manejar_login(usuario, password):
    try:
        if verificar_usuario(usuario, password):
            messagebox.showinfo('Login', f'Bienvenido {usuario}')
            app.destroy()
            SysManageWindow(usuario).mainloop()
        else:
            messagebox.showwarning('Login', 'Usuario o contraseña incorrectos')
    except Exception as e:
        messagebox.showerror('Error', f'Ocurrió un error:\n{e}')

if __name__ == '__main__':
    app = LoginWindow(on_login=manejar_login)
    app.mainloop()