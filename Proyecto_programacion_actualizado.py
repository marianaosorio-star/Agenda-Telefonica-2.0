import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import time
import tracemalloc


ARCHIVO_AGENDA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "contactos_agenda.json"
)


class Contacto:
    def __init__(self, nombre, telefono):
        self._nombre = nombre
        self._telefono = telefono

    def get_nombre(self):
        return self._nombre

    def get_telefono(self):
        return self._telefono

    def mostrar_info(self):
        return f"Nombre: {self._nombre} | Teléfono: {self._telefono}"

    def editar_contacto(self, nuevo_nombre=None, nuevo_telefono=None):
        if nuevo_nombre:
            self._nombre = nuevo_nombre
        if nuevo_telefono:
            self._telefono = nuevo_telefono

    def to_dict(self):
        return {
            "tipo": "contacto",
            "nombre": self._nombre,
            "telefono": self._telefono
        }


class ContactoPersonal(Contacto):
    def __init__(self, nombre, telefono, cumpleanos):
        super().__init__(nombre, telefono)
        self._cumpleanos = cumpleanos

    def get_cumpleanos(self):
        return self._cumpleanos

    def mostrar_info(self):
        base_info = super().mostrar_info()
        return f"{base_info} | Cumpleaños: {self._cumpleanos}"

    def editar_contacto(
        self, nuevo_nombre=None, nuevo_telefono=None, nuevo_cumpleanos=None
    ):
        super().editar_contacto(nuevo_nombre, nuevo_telefono)
        if nuevo_cumpleanos is not None:
            self._cumpleanos = nuevo_cumpleanos

    def to_dict(self):
        return {
            "tipo": "personal",
            "nombre": self._nombre,
            "telefono": self._telefono,
            "cumpleanos": self._cumpleanos
        }


class ContactoEmpresarial(Contacto):
    def __init__(self, nombre, telefono, empresa, cargo):
        super().__init__(nombre, telefono)
        self._empresa = empresa
        self.__cargo = cargo

    def get_empresa(self):
        return self._empresa

    def get_cargo(self):
        return self.__cargo

    def mostrar_info(self):
        base_info = super().mostrar_info()
        return (
            f"{base_info} | Empresa: {self._empresa} "
            f"| Cargo: {self.get_cargo()}"
        )

    def editar_contacto(
        self,
        nuevo_nombre=None,
        nuevo_telefono=None,
        nueva_empresa=None,
        nuevo_cargo=None
    ):
        super().editar_contacto(nuevo_nombre, nuevo_telefono)
        if nueva_empresa is not None:
            self._empresa = nueva_empresa
        if nuevo_cargo is not None:
            self.__cargo = nuevo_cargo

    def to_dict(self):
        return {
            "tipo": "empresarial",
            "nombre": self._nombre,
            "telefono": self._telefono,
            "empresa": self._empresa,
            "cargo": self.__cargo
        }


def guardar_agenda(agenda, ruta_archivo=ARCHIVO_AGENDA):
    datos = [contacto.to_dict() for contacto in agenda]
    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=4)


def cargar_agenda(ruta_archivo=ARCHIVO_AGENDA):
    if not os.path.exists(ruta_archivo):
        contactos_iniciales = [
            ContactoPersonal(
                "Valeria Parra", "3001234567", "12 de octubre"
            ),
            ContactoEmpresarial(
                "Diego Guerrero", "3119876543",
                "IUE Software", "Gerente de TI"
            )
        ]
        guardar_agenda(contactos_iniciales, ruta_archivo)
        return contactos_iniciales

    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    agenda_cargada = []
    for item in datos:
        tipo = item.get("tipo")
        nombre = item.get("nombre", "")
        telefono = item.get("telefono", "")

        if tipo == "personal":
            agenda_cargada.append(
                ContactoPersonal(
                    nombre,
                    telefono,
                    item.get("cumpleanos", "")
                )
            )
        elif tipo == "empresarial":
            agenda_cargada.append(
                ContactoEmpresarial(
                    nombre,
                    telefono,
                    item.get("empresa", ""),
                    item.get("cargo", "")
                )
            )
        else:
            agenda_cargada.append(Contacto(nombre, telefono))

    return agenda_cargada


class AgendaApp:
    def __init__(self, ventana, agenda):
        self.ventana = ventana
        self.agenda = agenda

        self.color_fondo = "#F4F6FA"
        self.color_panel = "#FFFFFF"
        self.color_azul = "#2457C5"
        self.color_texto = "#172033"
        self.color_secundario = "#687386"
        self.color_borde = "#E1E6EF"

        self.ventana.title("Agenda Telefónica 2.0")
        self.ventana.geometry("1050x680")
        self.ventana.minsize(850, 580)
        self.ventana.configure(bg=self.color_fondo)

        self.configurar_estilos()
        self.crear_interfaz()
        self.mostrar_contactos()

    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Treeview",
            background=self.color_panel,
            foreground=self.color_texto,
            fieldbackground=self.color_panel,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 10)
        )
        estilo.configure(
            "Treeview.Heading",
            background="#EDF1F7",
            foreground=self.color_texto,
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )
        estilo.map(
            "Treeview",
            background=[("selected", "#DCE7FF")],
            foreground=[("selected", self.color_texto)]
        )

    def crear_interfaz(self):
        encabezado = tk.Frame(self.ventana, bg=self.color_fondo)
        encabezado.pack(fill="x", padx=28, pady=(22, 14))

        tk.Label(
            encabezado,
            text="Agenda Telefónica",
            font=("Segoe UI", 23, "bold"),
            fg=self.color_texto,
            bg=self.color_fondo
        ).pack(anchor="w")

        tk.Label(
            encabezado,
            text="Administra tus contactos personales y empresariales",
            font=("Segoe UI", 10),
            fg=self.color_secundario,
            bg=self.color_fondo
        ).pack(anchor="w", pady=(3, 0))

        panel = tk.Frame(
            self.ventana,
            bg=self.color_panel,
            highlightbackground=self.color_borde,
            highlightthickness=1
        )
        panel.pack(fill="both", expand=True, padx=28, pady=(0, 24))

        barra = tk.Frame(panel, bg=self.color_panel)
        barra.pack(fill="x", padx=18, pady=18)

        self.boton(barra, "＋ Personal", self.agregar_personal).pack(
            side="left", padx=(0, 8)
        )
        self.boton(barra, "＋ Empresarial", self.agregar_empresarial).pack(
            side="left", padx=8
        )
        self.boton(
            barra, "Editar", self.editar_contacto_seleccionado,
            secundario=True
        ).pack(side="left", padx=8)
        self.boton(
            barra, "Mostrar todos", self.mostrar_contactos,
            secundario=True
        ).pack(side="left", padx=8)
        self.boton(
            barra, "Analizar rendimiento", self.analizar_rendimiento,
            secundario=True
        ).pack(side="left", padx=8)

        zona_busqueda = tk.Frame(barra, bg=self.color_panel)
        zona_busqueda.pack(side="right")

        self.campo_busqueda = tk.Entry(
            zona_busqueda,
            font=("Segoe UI", 10),
            width=24,
            relief="solid",
            bd=1
        )
        self.campo_busqueda.pack(side="left", ipady=7, padx=(0, 7))
        self.campo_busqueda.insert(0, "Buscar por nombre")

        self.campo_busqueda.bind(
            "<FocusIn>",
            lambda evento: self.limpiar_placeholder()
        )
        self.campo_busqueda.bind(
            "<Return>",
            lambda evento: self.buscar_contactos()
        )

        self.boton(
            zona_busqueda, "Buscar", self.buscar_contactos
        ).pack(side="left")

        self.etiqueta_estado = tk.Label(
            panel,
            text="Contactos registrados",
            font=("Segoe UI", 10, "bold"),
            fg=self.color_secundario,
            bg=self.color_panel
        )
        self.etiqueta_estado.pack(anchor="w", padx=20, pady=(0, 10))

        contenedor_tabla = tk.Frame(panel, bg=self.color_panel)
        contenedor_tabla.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        columnas = ("indice", "tipo", "nombre", "telefono", "detalle")
        self.tabla = ttk.Treeview(
            contenedor_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        self.tabla.heading("indice", text="#")
        self.tabla.heading("tipo", text="TIPO")
        self.tabla.heading("nombre", text="NOMBRE")
        self.tabla.heading("telefono", text="TELÉFONO")
        self.tabla.heading("detalle", text="INFORMACIÓN ADICIONAL")

        self.tabla.column("indice", width=45, anchor="center")
        self.tabla.column("tipo", width=130, anchor="center")
        self.tabla.column("nombre", width=190)
        self.tabla.column("telefono", width=140)
        self.tabla.column("detalle", width=300)

        barra_vertical = ttk.Scrollbar(
            contenedor_tabla,
            orient="vertical",
            command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=barra_vertical.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        barra_vertical.pack(side="right", fill="y")

        self.tabla.bind("<Double-1>", self.ver_detalle)

        tk.Label(
            self.ventana,
            text="Agenda Telefónica 2.0  •  Programación Orientada a Objetos",
            font=("Segoe UI", 9),
            fg=self.color_secundario,
            bg=self.color_fondo
        ).pack(pady=(0, 10))

    def boton(self, padre, texto, comando, secundario=False):
        if secundario:
            fondo = "#EAF0FC"
            color = self.color_azul
        else:
            fondo = self.color_azul
            color = "#FFFFFF"

        return tk.Button(
            padre,
            text=texto,
            command=comando,
            font=("Segoe UI", 9, "bold"),
            bg=fondo,
            fg=color,
            activebackground="#1946A5",
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            padx=13,
            pady=9,
            cursor="hand2"
        )

    def limpiar_placeholder(self):
        if self.campo_busqueda.get() == "Buscar por nombre":
            self.campo_busqueda.delete(0, tk.END)

    def agregar_personal(self):
        nombre = simpledialog.askstring(
            "Nuevo contacto personal", "Ingrese el nombre:",
            parent=self.ventana
        )
        if nombre is None:
            return

        telefono = simpledialog.askstring(
            "Nuevo contacto personal", "Ingrese el teléfono:",
            parent=self.ventana
        )
        if telefono is None:
            return

        cumpleanos = simpledialog.askstring(
            "Nuevo contacto personal", "Ingrese el cumpleaños:",
            parent=self.ventana
        )
        if cumpleanos is None:
            return

        nombre = nombre.strip()
        telefono = telefono.strip()
        cumpleanos = cumpleanos.strip()

        if not nombre or not telefono:
            messagebox.showerror(
                "Datos incompletos",
                "El nombre y el teléfono son obligatorios."
            )
            return

        nuevo_contacto = ContactoPersonal(
            nombre, telefono, cumpleanos
        )
        self.agenda.append(nuevo_contacto)
        guardar_agenda(self.agenda)
        self.mostrar_contactos()
        messagebox.showinfo(
            "Registro exitoso",
            "El contacto personal fue agregado y guardado correctamente."
        )

    def agregar_empresarial(self):
        nombre = simpledialog.askstring(
            "Nuevo contacto empresarial", "Ingrese el nombre:",
            parent=self.ventana
        )
        if nombre is None:
            return

        telefono = simpledialog.askstring(
            "Nuevo contacto empresarial", "Ingrese el teléfono:",
            parent=self.ventana
        )
        if telefono is None:
            return

        empresa = simpledialog.askstring(
            "Nuevo contacto empresarial", "Ingrese la empresa:",
            parent=self.ventana
        )
        if empresa is None:
            return

        cargo = simpledialog.askstring(
            "Nuevo contacto empresarial", "Ingrese el cargo:",
            parent=self.ventana
        )
        if cargo is None:
            return

        nombre = nombre.strip()
        telefono = telefono.strip()
        empresa = empresa.strip()
        cargo = cargo.strip()

        if not nombre or not telefono:
            messagebox.showerror(
                "Datos incompletos",
                "El nombre y el teléfono son obligatorios."
            )
            return

        nuevo_contacto = ContactoEmpresarial(
            nombre, telefono, empresa, cargo
        )
        self.agenda.append(nuevo_contacto)
        guardar_agenda(self.agenda)
        self.mostrar_contactos()
        messagebox.showinfo(
            "Registro exitoso",
            "El contacto empresarial fue agregado y guardado correctamente."
        )

    def editar_contacto_seleccionado(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning(
                "Sin selección",
                "Selecciona un contacto en la tabla para editarlo."
            )
            return

        valores = self.tabla.item(seleccion[0], "values")
        indice = int(valores[0])
        contacto = self.agenda[indice]

        titulo = "Editar contacto"
        if isinstance(contacto, ContactoPersonal):
            titulo = "Editar contacto personal"
        elif isinstance(contacto, ContactoEmpresarial):
            titulo = "Editar contacto empresarial"

        nombre = simpledialog.askstring(
            titulo,
            "Nombre:",
            initialvalue=contacto.get_nombre(),
            parent=self.ventana
        )
        if nombre is None:
            return

        telefono = simpledialog.askstring(
            titulo,
            "Teléfono:",
            initialvalue=contacto.get_telefono(),
            parent=self.ventana
        )
        if telefono is None:
            return

        nombre = nombre.strip()
        telefono = telefono.strip()

        if not nombre or not telefono:
            messagebox.showerror(
                "Datos incompletos",
                "El nombre y el teléfono son obligatorios."
            )
            return

        if isinstance(contacto, ContactoPersonal):
            cumpleanos = simpledialog.askstring(
                titulo,
                "Cumpleaños:",
                initialvalue=contacto.get_cumpleanos(),
                parent=self.ventana
            )
            if cumpleanos is None:
                return
            contacto.editar_contacto(
                nuevo_nombre=nombre,
                nuevo_telefono=telefono,
                nuevo_cumpleanos=cumpleanos.strip()
            )

        elif isinstance(contacto, ContactoEmpresarial):
            empresa = simpledialog.askstring(
                titulo,
                "Empresa:",
                initialvalue=contacto.get_empresa(),
                parent=self.ventana
            )
            if empresa is None:
                return

            cargo = simpledialog.askstring(
                titulo,
                "Cargo:",
                initialvalue=contacto.get_cargo(),
                parent=self.ventana
            )
            if cargo is None:
                return

            contacto.editar_contacto(
                nuevo_nombre=nombre,
                nuevo_telefono=telefono,
                nueva_empresa=empresa.strip(),
                nuevo_cargo=cargo.strip()
            )

        else:
            contacto.editar_contacto(
                nuevo_nombre=nombre,
                nuevo_telefono=telefono
            )

        guardar_agenda(self.agenda)
        self.mostrar_contactos()
        messagebox.showinfo(
            "Actualización exitosa",
            "El contacto fue actualizado y guardado correctamente."
        )

    def mostrar_contactos(self):
        contactos_con_indice = list(enumerate(self.agenda))
        self.actualizar_tabla(contactos_con_indice)
        self.etiqueta_estado.config(
            text=f"Contactos registrados: {len(self.agenda)}"
        )

    def buscar_contactos(self):
        busqueda = self.campo_busqueda.get().strip().lower()

        if not busqueda or busqueda == "buscar por nombre":
            self.mostrar_contactos()
            return

        encontrados = []
        for indice, contacto in enumerate(self.agenda):
            if busqueda in contacto.get_nombre().lower():
                encontrados.append((indice, contacto))

        self.actualizar_tabla(encontrados)
        self.etiqueta_estado.config(
            text=f"Resultados encontrados: {len(encontrados)}"
        )

        if not encontrados:
            messagebox.showinfo(
                "Búsqueda",
                "No se encontró ningún contacto con ese nombre."
            )

    def actualizar_tabla(self, contactos):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for indice, contacto in contactos:
            if isinstance(contacto, ContactoPersonal):
                tipo = "Personal"
                detalle = f"Cumpleaños: {contacto.get_cumpleanos()}"

            elif isinstance(contacto, ContactoEmpresarial):
                tipo = "Empresarial"
                detalle = (
                    f"Empresa: {contacto.get_empresa()} | "
                    f"Cargo: {contacto.get_cargo()}"
                )

            else:
                tipo = "Contacto"
                detalle = ""

            self.tabla.insert(
                "",
                "end",
                values=(
                    indice,
                    tipo,
                    contacto.get_nombre(),
                    contacto.get_telefono(),
                    detalle
                )
            )

    def analizar_rendimiento(self):
        try:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        except ImportError:
            messagebox.showerror(
                "Falta una biblioteca",
                "Para mostrar las gráficas debes instalar Matplotlib.\n\n"
                "Abre la terminal y ejecuta:\n"
                "pip install matplotlib"
            )
            return

        cantidades = [100, 500, 1000, 5000, 10000]
        tiempos_ms = []
        memoria_kb = []
        repeticiones = 30

        for cantidad in cantidades:
            tracemalloc.start()

            contactos_prueba = [
                ContactoPersonal(
                    f"Contacto {i:05d}",
                    f"300{i:07d}",
                    "No registrado"
                )
                for i in range(cantidad)
            ]

            memoria_actual, memoria_pico = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            memoria_kb.append(memoria_pico / 1024)

            termino = f"contacto {cantidad - 1:05d}".lower()
            duraciones = []

            for _ in range(repeticiones):
                inicio = time.perf_counter()

                for contacto in contactos_prueba:
                    if termino in contacto.get_nombre().lower():
                        break

                fin = time.perf_counter()
                duraciones.append(fin - inicio)

            promedio_ms = (sum(duraciones) / len(duraciones)) * 1000
            tiempos_ms.append(promedio_ms)

            del contactos_prueba

        ventana_analisis = tk.Toplevel(self.ventana)
        ventana_analisis.title("Análisis de rendimiento")
        ventana_analisis.geometry("1050x720")
        ventana_analisis.minsize(850, 600)
        ventana_analisis.configure(bg=self.color_fondo)

        encabezado = tk.Frame(
            ventana_analisis, bg=self.color_fondo
        )
        encabezado.pack(fill="x", padx=22, pady=(18, 8))

        tk.Label(
            encabezado,
            text="Análisis de rendimiento",
            font=("Segoe UI", 19, "bold"),
            fg=self.color_texto,
            bg=self.color_fondo
        ).pack(anchor="w")

        tk.Label(
            encabezado,
            text=(
                "Prueba experimental de búsqueda lineal y memoria "
                "para diferentes tamaños de agenda."
            ),
            font=("Segoe UI", 10),
            fg=self.color_secundario,
            bg=self.color_fondo
        ).pack(anchor="w", pady=(3, 0))

        marco_tabla = tk.Frame(
            ventana_analisis,
            bg=self.color_panel,
            highlightbackground=self.color_borde,
            highlightthickness=1
        )
        marco_tabla.pack(fill="x", padx=22, pady=10)

        tk.Label(
            marco_tabla,
            text="Resultados experimentales",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_panel,
            fg=self.color_texto
        ).pack(anchor="w", padx=12, pady=(10, 5))

        columnas = ("cantidad", "tiempo", "memoria")
        tabla_resultados = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            height=5
        )
        tabla_resultados.heading("cantidad", text="CONTACTOS")
        tabla_resultados.heading("tiempo", text="TIEMPO PROMEDIO (ms)")
        tabla_resultados.heading("memoria", text="MEMORIA PICO (KB)")
        tabla_resultados.column("cantidad", anchor="center", width=180)
        tabla_resultados.column("tiempo", anchor="center", width=240)
        tabla_resultados.column("memoria", anchor="center", width=240)

        for cantidad, tiempo, memoria in zip(
            cantidades, tiempos_ms, memoria_kb
        ):
            tabla_resultados.insert(
                "", "end",
                values=(
                    f"{cantidad:,}".replace(",", "."),
                    f"{tiempo:.6f}",
                    f"{memoria:.2f}"
                )
            )

        tabla_resultados.pack(fill="x", padx=12, pady=(0, 12))

        figura = Figure(figsize=(10, 3.4), dpi=100)
        grafica_tiempo = figura.add_subplot(1, 2, 1)
        grafica_memoria = figura.add_subplot(1, 2, 2)

        grafica_tiempo.plot(
            cantidades, tiempos_ms, marker="o", linewidth=2
        )
        grafica_tiempo.set_title("Tiempo de búsqueda")
        grafica_tiempo.set_xlabel("Cantidad de contactos")
        grafica_tiempo.set_ylabel("Tiempo promedio (ms)")
        grafica_tiempo.grid(True, alpha=0.3)

        grafica_memoria.plot(
            cantidades, memoria_kb, marker="o", linewidth=2
        )
        grafica_memoria.set_title("Consumo de memoria")
        grafica_memoria.set_xlabel("Cantidad de contactos")
        grafica_memoria.set_ylabel("Memoria pico (KB)")
        grafica_memoria.grid(True, alpha=0.3)

        figura.tight_layout()

        contenedor_grafica = tk.Frame(
            ventana_analisis, bg=self.color_fondo
        )
        contenedor_grafica.pack(
            fill="both", expand=True, padx=18, pady=(0, 8)
        )

        lienzo = FigureCanvasTkAgg(
            figura, master=contenedor_grafica
        )
        lienzo.draw()
        lienzo.get_tk_widget().pack(fill="both", expand=True)

        nota = (
            "Interpretación: la búsqueda recorre una lista hasta encontrar "
            "el contacto. En el peor caso revisa n elementos, por eso su "
            "complejidad teórica es O(n). La memoria aumenta al crear más "
            "objetos. Los valores mostrados son mediciones de este equipo "
            "y pueden variar según el computador y los programas abiertos."
        )
        tk.Label(
            ventana_analisis,
            text=nota,
            wraplength=980,
            justify="left",
            font=("Segoe UI", 9),
            fg=self.color_secundario,
            bg=self.color_fondo
        ).pack(fill="x", padx=24, pady=(0, 14))

    def ver_detalle(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return

        valores = self.tabla.item(seleccion[0], "values")
        indice = int(valores[0])
        contacto = self.agenda[indice]

        messagebox.showinfo(
            "Información del contacto",
            contacto.mostrar_info()
        )


if __name__ == "__main__":
    agenda = cargar_agenda()

    ventana = tk.Tk()
    aplicacion = AgendaApp(ventana, agenda)
    ventana.mainloop()