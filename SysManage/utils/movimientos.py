from utils.base_de_datos import Database
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import pandas as pd
import mysql.connector as mc


class Movimientos:
    def __init__(self, parent):
        self.parent = parent
        self.db = Database()
        self.ventana = None

        self.frame = tk.Frame(parent, bg='#F7FAFF')
        self.frame.pack(expand=True, fill='both')

        tk.Label(self.frame, text='Registro de Movimientos', bg='#F7FAFF', fg='#3D3D3D', font=('Segoe UI', 24, 'bold')).pack(pady=20)

        self.frame_busqueda = tk.Frame(self.frame, bg='#F7FAFF')
        self.frame_busqueda.pack(fill='x', padx=20, pady=(0,10))

        tk.Label(self.frame_busqueda, text='Buscar movimiento:', bg='#F7FAFF', font=('Segoe UI',12)).pack(side='left')
        self.entry_buscar = tk.Entry(self.frame_busqueda, font=('Segoe UI',12))
        self.entry_buscar.pack(side='left', padx=10)

        for txt, cmd, color in (
            ('Buscar', self.buscar_movimiento, '#7AA7FF'),
            ('Restablecer', self.cargar_datos, '#A4C9FF'),
            ('Exportar Excel', self.exportar_excel, '#2ECC71')
        ):
            tk.Button(self.frame_busqueda, text=txt, command=cmd, bg=color, fg='white', font=('Segoe UI',12), bd=0, padx=10, pady=5).pack(side='left', padx=5)

        columnas = ('ID','Producto','Tipo','Cantidad','Fecha')
        self.tree = ttk.Treeview(self.frame, columns=columnas, show='headings')
        self.tree.pack(expand=True, fill='both', padx=20, pady=10)
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor='center')

        self.frame_acciones = tk.Frame(self.frame, bg='#F7FAFF')
        self.frame_acciones.pack(fill='x', padx=20, pady=10)
        for txt, cmd, color in (
            ('Agregar', self.agregar_movimiento, '#43EE00'),
            ('Modificar', self.modificar_movimiento, '#FFA500'),
            ('Eliminar', self.eliminar_movimiento, '#FF3C3C')
        ):
            tk.Button(self.frame_acciones, text=txt, command=cmd, bg=color, fg='white', font=('Segoe UI',12), bd=0, padx=10, pady=5).pack(side='left', padx=5)

        self.cargar_datos()

    def cargar_datos(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        cur = self.db.cursor()
        try:
            cur.execute('SELECT m.id_movimiento, p.nombre, m.tipo_movimiento, m.cantidad, m.fecha FROM movimientos m JOIN productos p ON m.id_producto=p.id_producto')
            for row in cur.fetchall():
                self.tree.insert('', 'end', values=row)
        except mc.Error as e:
            messagebox.showerror('Error', f'No se pudieron cargar los movimientos:\n{e}')
        finally:
            cur.close()
            self.db.cerrar()

    def buscar_movimiento(self):
        texto = self.entry_buscar.get().strip()
        if not texto:
            self.cargar_datos()
            return
        for i in self.tree.get_children():
            self.tree.delete(i)
        cur = self.db.cursor()
        try:
            cur.execute('SELECT m.id_movimiento, p.nombre, m.tipo_movimiento, m.cantidad, m.fecha FROM movimientos m JOIN productos p ON m.id_producto=p.id_producto WHERE p.nombre LIKE %s', (f'%{texto}%',))
            for row in cur.fetchall():
                self.tree.insert('', 'end', values=row)
        except mc.Error as e:
            messagebox.showerror('Error', f'Error en la búsqueda:\n{e}')
        finally:
            cur.close()
            self.db.cerrar()

    def exportar_excel(self):
        ruta = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Archivos Excel','*.xlsx')])
        if not ruta:
            return
        conn = self.db.conectar()
        if not conn:
            return
        try:
            df = pd.read_sql('SELECT m.id_movimiento AS ID, p.nombre AS Producto, m.tipo_movimiento AS Tipo, m.cantidad AS Cantidad, m.fecha AS Fecha FROM movimientos m JOIN productos p ON m.id_producto=p.id_producto', conn)
            df.to_excel(ruta, index=False)
            messagebox.showinfo('Éxito','Archivo exportado correctamente')
        except Exception as e:
            messagebox.showerror('Error', f'Error al exportar:\n{e}')
        finally:
            self.db.cerrar()

    def agregar_movimiento(self):
        self.abrir_formulario('Agregar', None)

    def modificar_movimiento(self):
        sel = self.tree.selection()
        if not sel:
            return
        self.abrir_formulario('Modificar', self.tree.item(sel[0], 'values'))

    def abrir_formulario(self, modo, datos):
        if self.ventana and self.ventana.winfo_exists():
            self.ventana.focus()
            return
        self.modo = modo
        self.ventana = tk.Toplevel(self.parent)
        self.ventana.geometry('750x480')
        self.ventana.configure(bg='#F7FAFF')

        frame_form = tk.Frame(self.ventana, bg='#F7FAFF')
        frame_form.pack(padx=20, pady=10, fill='x')

        tk.Label(frame_form, text='Producto', bg='#F7FAFF').grid(row=0, column=0, sticky='w', pady=5)
        tk.Label(frame_form, text='Tipo', bg='#F7FAFF').grid(row=1, column=0, sticky='w', pady=5)
        tk.Label(frame_form, text='Cantidad', bg='#F7FAFF').grid(row=2, column=0, sticky='w', pady=5)
        tk.Label(frame_form, text='Fecha', bg='#F7FAFF').grid(row=3, column=0, sticky='w', pady=5)

        self.combo_producto = ttk.Combobox(frame_form, state='readonly')
        self.combo_tipo = ttk.Combobox(frame_form, values=['entrada','salida'], state='readonly')
        self.entry_cantidad = tk.Entry(frame_form)
        self.entry_fecha = tk.Entry(frame_form)

        self.combo_producto.grid(row=0, column=1, padx=10, pady=5, sticky='ew')
        self.combo_tipo.grid(row=1, column=1, padx=10, pady=5, sticky='ew')
        self.entry_cantidad.grid(row=2, column=1, padx=10, pady=5, sticky='ew')
        self.entry_fecha.grid(row=3, column=1, padx=10, pady=5, sticky='ew')
        frame_form.grid_columnconfigure(1, weight=1)

        cur = self.db.cursor()
        cur.execute('SELECT id_producto, nombre FROM productos')
        self.productos = cur.fetchall()
        self.combo_producto['values'] = [p[1] for p in self.productos]
        cur.close()
        self.db.cerrar()
        self.combo_tipo.current(0)
        self.entry_fecha.insert(0, datetime.now().strftime('%Y-%m-%d'))

        if datos:
            self.movimiento_id = datos[0]
            self.combo_producto.set(datos[1])
            self.combo_tipo.set(datos[2])
            self.entry_cantidad.insert(0, datos[3])
            self.entry_fecha.insert(0, datos[4])

        tk.Button(frame_form, text=modo, bg='#43EE00', fg='white', bd=0, font=('Segoe UI',12,'bold'), command=self.guardar_formulario).grid(row=4, column=1, sticky='e', pady=10)

        self.lbl_estado = tk.Label(self.ventana, bg='#F7FAFF', font=('Segoe UI',10,'bold'))
        self.lbl_estado.pack()

        frame_tabla = tk.Frame(self.ventana, bg='#F7FAFF')
        frame_tabla.pack(expand=True, fill='both', padx=20, pady=10)

        self.tree_temp = ttk.Treeview(frame_tabla, columns=('Producto','Tipo','Cantidad','Fecha'), show='headings')
        for col in ('Producto','Tipo','Cantidad','Fecha'):
            self.tree_temp.heading(col, text=col)
            self.tree_temp.column(col, anchor='center')

        scroll = ttk.Scrollbar(frame_tabla, orient='vertical', command=self.tree_temp.yview)
        self.tree_temp.configure(yscrollcommand=scroll.set)

        self.tree_temp.pack(side='left', expand=True, fill='both')
        scroll.pack(side='right', fill='y')

        self.cargar_datos_temporal()

    def cargar_datos_temporal(self):
        for i in self.tree_temp.get_children():
            self.tree_temp.delete(i)
        cur = self.db.cursor()
        cur.execute('SELECT p.nombre, m.tipo_movimiento, m.cantidad, m.fecha FROM movimientos m JOIN productos p ON m.id_producto=p.id_producto ORDER BY m.id_movimiento DESC LIMIT 20')
        for row in cur.fetchall():
            self.tree_temp.insert('', 'end', values=row)
        cur.close()

    def guardar_formulario(self):
        idx = self.combo_producto.current()
        if idx==-1 or not self.entry_cantidad.get().isdigit():
            self.lbl_estado.config(text='❌ Datos inválidos', fg='red')
            return

        cur = self.db.cursor()
        try:
            if self.modo=='Agregar':
                cur.execute('INSERT INTO movimientos (id_producto, fecha, tipo_movimiento, cantidad) VALUES (%s,%s,%s,%s)',
                            (self.productos[idx][0], self.entry_fecha.get(), self.combo_tipo.get(), self.entry_cantidad.get()))
            else:
                cur.execute('UPDATE movimientos SET id_producto=%s, fecha=%s, tipo_movimiento=%s, cantidad=%s WHERE id_movimiento=%s',
                            (self.productos[idx][0], self.entry_fecha.get(), self.combo_tipo.get(), self.entry_cantidad.get(), self.movimiento_id))
            self.db.conn.commit()

            self.tree_temp.insert('', 'end', values=(self.combo_producto.get(), self.combo_tipo.get(), self.entry_cantidad.get(), self.entry_fecha.get()))
            self.lbl_estado.config(text='✔ Operación exitosa', fg='green')
            self.entry_cantidad.delete(0, tk.END)
            self.cargar_datos()
        except mc.Error as e:
            self.lbl_estado.config(text=f'❌ Error: {e}', fg='red')
        finally:
            cur.close()
            self.db.cerrar()

    def eliminar_movimiento(self):
        sel = self.tree.selection()
        if not sel:
            return
        if not messagebox.askyesno('Confirmar', '¿Está seguro de eliminar este movimiento?'):
            return
        cur = self.db.cursor()
        try:
            cur.execute('DELETE FROM movimientos WHERE id_movimiento=%s', (self.tree.item(sel[0],'values')[0],))
            self.db.conn.commit()
            self.tree.delete(sel[0])
            if self.ventana and self.ventana.winfo_exists():
                self.cargar_datos_temporal()
        except mc.Error as e:
            messagebox.showerror('Error', f'Error al eliminar:\n{e}')
        finally:
            cur.close()
            self.db.cerrar()