from utils.base_de_datos import Database
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import pandas as pd
import mysql.connector as mc


class Existencias:
    def __init__(self, parent):
        self.parent = parent
        self.db = Database()
        self.ventana = None

        self.frame = tk.Frame(parent, bg='#F7FAFF')
        self.frame.pack(expand=True, fill='both')

        tk.Label(self.frame, text='Control de Existencias', bg='#F7FAFF', fg='#3D3D3D', font=('Segoe UI', 24, 'bold')).pack(pady=20)

        self.frame_busqueda = tk.Frame(self.frame, bg='#F7FAFF')
        self.frame_busqueda.pack(fill='x', padx=20, pady=(0, 10))

        tk.Label(self.frame_busqueda, text='Buscar existencia:', bg='#F7FAFF', font=('Segoe UI', 12)).pack(side='left')

        self.entry_buscar = tk.Entry(self.frame_busqueda, font=('Segoe UI', 12))
        self.entry_buscar.pack(side='left', padx=10)

        for txt, cmd, color in (
            ('Buscar', self.buscar_existencia, '#7AA7FF'),
            ('Restablecer', self.cargar_datos, '#A4C9FF'),
            ('Exportar Excel', self.exportar_excel, '#2ECC71')
        ):
            tk.Button(self.frame_busqueda, text=txt, command=cmd, bg=color, fg='white', font=('Segoe UI', 12), bd=0, padx=10, pady=5).pack(side='left', padx=5)

        columnas = ('ID', 'Producto', 'Fecha', 'Cantidad', 'Costo Unitario')
        self.tree = ttk.Treeview(self.frame, columns=columnas, show='headings')
        self.tree.pack(expand=True, fill='both', padx=20, pady=10)

        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor='center')

        self.frame_acciones = tk.Frame(self.frame, bg='#F7FAFF')
        self.frame_acciones.pack(fill='x', padx=20, pady=10)

        for txt, cmd, color in (
            ('Agregar', self.agregar_existencia, '#43EE00'),
            ('Modificar', self.modificar_existencia, '#FFA500'),
            ('Eliminar', self.eliminar_existencia, '#FF3C3C')
        ):
            tk.Button(self.frame_acciones, text=txt, command=cmd, bg=color, fg='white', font=('Segoe UI', 12), bd=0, padx=10, pady=5).pack(side='left', padx=5)

        self.cargar_datos()

    def cargar_datos(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        cur = self.db.cursor()
        if not cur:
            return
        try:
            cur.execute('SELECT e.id_existencia, p.nombre, e.fecha, e.cantidad, e.costo_unitario FROM existencias e JOIN productos p ON e.id_producto = p.id_producto')
            for row in cur.fetchall():
                self.tree.insert('', 'end', values=row)
        except mc.Error as e:
            messagebox.showerror('Error', f'No se pudieron cargar las existencias:\n{e}')
        finally:
            cur.close()
            self.db.cerrar()

    def buscar_existencia(self):
        texto = self.entry_buscar.get().strip()
        if not texto:
            self.cargar_datos()
            return
        for i in self.tree.get_children():
            self.tree.delete(i)
        cur = self.db.cursor()
        if not cur:
            return
        try:
            cur.execute('SELECT e.id_existencia, p.nombre, e.fecha, e.cantidad, e.costo_unitario FROM existencias e JOIN productos p ON e.id_producto = p.id_producto WHERE p.nombre LIKE %s', (f'%{texto}%',))
            for row in cur.fetchall():
                self.tree.insert('', 'end', values=row)
        except mc.Error as e:
            messagebox.showerror('Error', f'No se pudo realizar la búsqueda:\n{e}')
        finally:
            cur.close()
            self.db.cerrar()

    def exportar_excel(self):
        ruta = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Archivos Excel', '*.xlsx')])
        if not ruta:
            return
        conn = self.db.conectar()
        if not conn:
            return
        try:
            df = pd.read_sql('SELECT e.id_existencia AS ID, p.nombre AS Producto, e.fecha AS Fecha, e.cantidad AS Cantidad, e.costo_unitario AS Costo_Unitario FROM existencias e JOIN productos p ON e.id_producto = p.id_producto', conn)
            df.to_excel(ruta, index=False)
            messagebox.showinfo('Éxito', 'Archivo exportado correctamente')
        except Exception as e:
            messagebox.showerror('Error', f'Error al exportar:\n{e}')
        finally:
            self.db.cerrar()

    def agregar_existencia(self):
        if self.ventana and self.ventana.winfo_exists():
            self.ventana.focus()
            return

        self.ventana = tk.Toplevel(self.parent)
        self.ventana.geometry('750x480')
        self.ventana.configure(bg='#F7FAFF')

        frame_form = tk.Frame(self.ventana, bg='#F7FAFF')
        frame_form.pack(padx=20, pady=10, fill='x')

        tk.Label(frame_form, text='Producto', bg='#F7FAFF').grid(row=0, column=0, sticky='w', pady=5)
        tk.Label(frame_form, text='Fecha', bg='#F7FAFF').grid(row=1, column=0, sticky='w', pady=5)
        tk.Label(frame_form, text='Cantidad', bg='#F7FAFF').grid(row=2, column=0, sticky='w', pady=5)
        tk.Label(frame_form, text='Costo', bg='#F7FAFF').grid(row=3, column=0, sticky='w', pady=5)

        self.combo_producto = ttk.Combobox(frame_form, state='readonly')
        self.combo_producto.grid(row=0, column=1, sticky='ew', pady=5)

        cur = self.db.cursor()
        if cur:
            try:
                cur.execute('SELECT id_producto, nombre FROM productos')
                self.productos = cur.fetchall()
                self.combo_producto['values'] = [p[1] for p in self.productos]
            except mc.Error as e:
                messagebox.showerror('Error', f'No se pudieron cargar los productos:\n{e}')
            finally:
                cur.close()

        self.entry_fecha = tk.Entry(frame_form)
        self.entry_fecha.grid(row=1, column=1, sticky='ew', pady=5)
        self.entry_fecha.insert(0, datetime.now().strftime('%Y-%m-%d'))

        self.entry_cantidad = tk.Entry(frame_form)
        self.entry_cantidad.grid(row=2, column=1, sticky='ew', pady=5)

        self.entry_costo = tk.Entry(frame_form)
        self.entry_costo.grid(row=3, column=1, sticky='ew', pady=5)

        frame_form.grid_columnconfigure(1, weight=1)

        btn_guardar = tk.Button(self.ventana, text='Guardar', bg='#43EE00', fg='white', bd=0, font=('Segoe UI', 12, 'bold'), command=self.guardar_existencia)
        btn_guardar.pack(pady=10)

        frame_tabla = tk.Frame(self.ventana, bg='#F7FAFF')
        frame_tabla.pack(expand=True, fill='both', padx=20, pady=10)

        columnas = ('ID', 'Producto', 'Fecha', 'Cantidad', 'Costo Unitario')
        self.tree_temp = ttk.Treeview(frame_tabla, columns=columnas, show='headings')
        for col in columnas:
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
        if not cur:
            return
        try:
            cur.execute('SELECT e.id_existencia, p.nombre, e.fecha, e.cantidad, e.costo_unitario FROM existencias e JOIN productos p ON e.id_producto = p.id_producto ORDER BY e.id_existencia DESC LIMIT 20')
            for row in cur.fetchall():
                self.tree_temp.insert('', 'end', values=row)
        except mc.Error as e:
            messagebox.showerror('Error', f'No se pudieron cargar las existencias:\n{e}')
        finally:
            cur.close()

    def guardar_existencia(self):
        idx = self.combo_producto.current()
        if idx == -1:
            return
        if not self.entry_cantidad.get().isdigit():
            messagebox.showerror('Error', 'Cantidad inválida')
            return
        try:
            float(self.entry_costo.get())
        except ValueError:
            messagebox.showerror('Error', 'Costo inválido')
            return

        cur = self.db.cursor()
        if not cur:
            return
        try:
            cur.execute('INSERT INTO existencias (id_producto, fecha, cantidad, costo_unitario) VALUES (%s,%s,%s,%s)', (
                self.productos[idx][0], self.entry_fecha.get(), self.entry_cantidad.get(), self.entry_costo.get()
            ))
            self.db.conn.commit()
            self.entry_cantidad.delete(0, tk.END)
            self.entry_costo.delete(0, tk.END)
            self.cargar_datos_temporal()
            self.cargar_datos()
        except mc.Error as e:
            messagebox.showerror('Error', f'Error al guardar:\n{e}')
        finally:
            cur.close()

    def modificar_existencia(self):
        sel = self.tree.selection()
        if not sel:
            return
        valores = self.tree.item(sel[0], 'values')
        self.existencia_id = valores[0]

        self.ventana_mod = tk.Toplevel(self.parent)
        self.ventana_mod.geometry('400x250')
        self.ventana_mod.configure(bg='#F7FAFF')

        frame = tk.Frame(self.ventana_mod, bg='#F7FAFF')
        frame.pack(padx=20, pady=20, fill='x')

        tk.Label(frame, text='Fecha', bg='#F7FAFF').grid(row=0, column=0, sticky='w', pady=5)
        self.entry_fecha_mod = tk.Entry(frame)
        self.entry_fecha_mod.grid(row=0, column=1, sticky='ew', pady=5)
        self.entry_fecha_mod.insert(0, valores[2])

        tk.Label(frame, text='Cantidad', bg='#F7FAFF').grid(row=1, column=0, sticky='w', pady=5)
        self.entry_cantidad_mod = tk.Entry(frame)
        self.entry_cantidad_mod.grid(row=1, column=1, sticky='ew', pady=5)
        self.entry_cantidad_mod.insert(0, valores[3])

        tk.Label(frame, text='Costo', bg='#F7FAFF').grid(row=2, column=0, sticky='w', pady=5)
        self.entry_costo_mod = tk.Entry(frame)
        self.entry_costo_mod.grid(row=2, column=1, sticky='ew', pady=5)
        self.entry_costo_mod.insert(0, valores[4])

        frame.grid_columnconfigure(1, weight=1)

        tk.Button(self.ventana_mod, text='Guardar', bg='#43EE00', fg='white', bd=0, font=('Segoe UI', 12, 'bold'), command=self.guardar_modificacion).pack(pady=10)

    def guardar_modificacion(self):
        if not self.entry_cantidad_mod.get().isdigit():
            messagebox.showerror('Error', 'Cantidad inválida')
            return
        try:
            float(self.entry_costo_mod.get())
        except ValueError:
            messagebox.showerror('Error', 'Costo inválido')
            return

        cur = self.db.cursor()
        if not cur:
            return
        try:
            cur.execute('UPDATE existencias SET fecha=%s, cantidad=%s, costo_unitario=%s WHERE id_existencia=%s', (
                self.entry_fecha_mod.get(), self.entry_cantidad_mod.get(), self.entry_costo_mod.get(), self.existencia_id
            ))
            self.db.conn.commit()
            self.ventana_mod.destroy()
            self.cargar_datos()
            if self.ventana and self.ventana.winfo_exists():
                self.cargar_datos_temporal()
        except mc.Error as e:
            messagebox.showerror('Error', f'Error al modificar:\n{e}')
        finally:
            cur.close()

    def eliminar_existencia(self):
        sel = self.tree.selection()
        if not sel:
            return
        if not messagebox.askyesno('Confirmar', '¿Está seguro de eliminar esta existencia?'):
            return
        cur = self.db.cursor()
        if not cur:
            return
        try:
            cur.execute('DELETE FROM existencias WHERE id_existencia=%s', (self.tree.item(sel[0], 'values')[0],))
            self.db.conn.commit()
            self.tree.delete(sel[0])
            if self.ventana and self.ventana.winfo_exists():
                self.cargar_datos_temporal()
        except mc.Error as e:
            messagebox.showerror('Error', f'Error al eliminar:\n{e}')
        finally:
            cur.close()