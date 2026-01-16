import mysql.connector as mc
from tkinter import messagebox

class Database:
    '''Clase para manejar la conexión y el cursor de la base de datos.'''
    def __init__(self, host='localhost', user='root', password='', database='La_hacienda'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.conn = None

    def conectar(self):
        try:
            self.conn = mc.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
            )
            return self.conn
        except mc.Error as e:
            messagebox.showerror('Base de datos', f'Error de conexión:\n{e}')
            self.conn = None
            return None

    def cerrar(self):
        try:
            if self.conn:
                self.conn.close()
        except:
            pass
        finally:
            self.conn = None

    def cursor(self):
        if not self.conn:
            if not self.conectar():
                return None
        try:
            return self.conn.cursor()
        except mc.Error as e:
            messagebox.showerror('Base de datos', f'Error al crear cursor:\n{e}')
            return None