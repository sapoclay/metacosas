"""
Interfaz gráfica de la aplicación MetaCosas
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import webbrowser
from pathlib import Path

from .. import __app_name__, __version__
from ..config import obtener_tipo_archivo, obtener_dependencias_faltantes
from ..utils import obtener_metadatos_sistema
from ..handlers import obtener_manejador, obtener_manejador_sistema


class MetadataEditorApp:
    """Aplicación principal para editar metadatos de archivos"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{__app_name__} - Editor de Metadatos")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        self.current_file: str | None = None
        self.metadata: dict = {}
        self.file_type: str | None = None
        self.handler = None
        self.system_handler = obtener_manejador_sistema()
        self.metadata_entries: dict = {}
        self.system_entries: dict = {}
        
        self._crear_menu()
        self._configurar_interfaz()
        self._verificar_dependencias()
    
    def _crear_menu(self):
        """Crea el menú superior de la aplicación"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Archivo
        menu_archivo = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        menu_archivo.add_command(label="Salir", command=self.root.quit, accelerator="Alt+F4")
        
        # Menú Opciones
        menu_opciones = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Opciones", menu=menu_opciones)
        menu_opciones.add_command(label="Acerca de...", command=self._mostrar_about)
    
    def _mostrar_about(self):
        """Muestra la ventana Acerca de"""
        about_window = tk.Toplevel(self.root)
        about_window.title("Acerca de MetaCosas")
        about_window.geometry("500x550")
        about_window.resizable(False, False)
        about_window.transient(self.root)
        about_window.grab_set()
        
        # Centrar ventana
        about_window.update_idletasks()
        x = (about_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (about_window.winfo_screenheight() // 2) - (550 // 2)
        about_window.geometry(f"500x550+{x}+{y}")
        
        # Frame principal
        main_frame = ttk.Frame(about_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Logo
        try:
            logo_path = Path(__file__).parent.parent / "img" / "logo.png"
            logo_image = tk.PhotoImage(file=str(logo_path))
            # Redimensionar si es muy grande
            if logo_image.width() > 150 or logo_image.height() > 150:
                logo_image = logo_image.subsample(max(1, logo_image.width() // 150), 
                                                   max(1, logo_image.height() // 150))
            logo_label = tk.Label(main_frame, image=logo_image, bg='#f0f0f0')
            setattr(logo_label, 'image', logo_image)  # Mantener referencia
            logo_label.pack(pady=(0, 15))
        except Exception:
            # Si no se puede cargar el logo, mostrar texto
            logo_label = ttk.Label(main_frame, text="🔧 MetaCosas", 
                                   font=('Arial', 24, 'bold'))
            logo_label.pack(pady=(0, 15))
        
        # Título y versión
        ttk.Label(main_frame, text=f"{__app_name__} v{__version__}", 
                  font=('Arial', 14, 'bold')).pack()
        
        # Descripción con scroll
        desc_frame = ttk.Frame(main_frame)
        desc_frame.pack(fill=tk.BOTH, expand=True, pady=15)
        
        descripcion = """MetaCosas es una aplicación de escritorio para visualizar y editar metadatos de diversos tipos de archivos.

Características principales:

• Visualización de metadatos del sistema (tamaño, fechas, permisos)
• Edición de metadatos EXIF en imágenes (JPG, PNG, TIFF, etc.)
• Edición de metadatos en documentos PDF
• Edición de propiedades en documentos Office (DOCX, XLSX, PPTX)
• Edición de metadatos en documentos ODF (ODT, ODS, ODP)
• Edición de tags en archivos de audio (MP3, FLAC, etc.)
• Edición de metadatos en archivos de video (MP4, MKV, etc.)
• Exportación de metadatos a formato JSON

La aplicación utiliza librerías especializadas para cada tipo de archivo, permitiendo una edición precisa y segura de los metadatos.

Desarrollado con Python, Tkinter, 🚬 y ☕ por entreunosyceros.

Licencia: Software libre."""
        
        desc_text = scrolledtext.ScrolledText(desc_frame, wrap=tk.WORD, 
                                               font=('Arial', 10), 
                                               height=10, state='normal',
                                               relief='flat', bg='#f5f5f5')
        desc_text.pack(fill=tk.BOTH, expand=True)
        desc_text.insert(tk.END, descripcion)
        desc_text.config(state='disabled')
        
        # Botón GitHub
        def abrir_github():
            webbrowser.open("https://github.com/sapoclay/metacosas")
        
        github_btn = ttk.Button(main_frame, text="🌐 Visitar GitHub", 
                                command=abrir_github)
        github_btn.pack(pady=(10, 0))
        
        # Botón Cerrar
        ttk.Button(main_frame, text="Cerrar", 
                   command=about_window.destroy).pack(pady=(10, 0))
    
    def _verificar_dependencias(self):
        """Verifica qué librerías están disponibles"""
        missing = obtener_dependencias_faltantes()
        
        if missing:
            msg = "Algunas librerías opcionales no están instaladas:\n\n"
            msg += "\n".join(f"• {lib}" for lib in missing)
            msg += "\n\nInstálalas con:\npip install pillow pypdf mutagen python-docx openpyxl piexif"
            messagebox.showwarning("Dependencias faltantes", msg)
    
    def _configurar_interfaz(self):
        """Configura la interfaz de usuario"""
        # Estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Barra superior - Carga de archivos
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)
        
        ttk.Label(top_frame, text="Archivo:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.file_label = ttk.Label(top_frame, text="Ningún archivo cargado", 
                                     foreground="gray", font=('Arial', 9))
        self.file_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        ttk.Button(top_frame, text="📂 Cargar Archivo", 
                   command=self._cargar_archivo).pack(side=tk.RIGHT, padx=5)
        
        # Separador
        ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        # Frame principal con panel izquierdo y derecho
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel izquierdo - Información del archivo
        left_frame = ttk.LabelFrame(main_frame, text="Información del Archivo", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.info_text = scrolledtext.ScrolledText(left_frame, width=40, height=20,
                                                    font=('Consolas', 9), state='disabled',
                                                    wrap=tk.WORD)
        self.info_text.pack(fill=tk.BOTH, expand=True)
        
        # Panel derecho - Editor de metadatos
        right_frame = ttk.LabelFrame(main_frame, text="Editor de Metadatos", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Área de scroll para metadatos editables
        canvas = tk.Canvas(right_frame, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=canvas.yview)
        self.metadata_frame = ttk.Frame(canvas)
        
        self.canvas_window = canvas.create_window((0, 0), window=self.metadata_frame, anchor="nw")
        
        self.metadata_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        def on_canvas_configure(event):
            canvas.itemconfig(self.canvas_window, width=event.width)
        canvas.bind("<Configure>", on_canvas_configure)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas = canvas
        
        # Barra inferior - Botones de acción
        bottom_frame = ttk.Frame(self.root, padding="10")
        bottom_frame.pack(fill=tk.X)
        
        ttk.Button(bottom_frame, text="💾 Guardar Cambios", 
                   command=self._guardar_metadatos).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="🔄 Recargar", 
                   command=self._recargar_archivo).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="📋 Exportar JSON", 
                   command=self._exportar_json).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="❌ Salir", 
                   command=self.root.quit).pack(side=tk.RIGHT, padx=5)
    
    def _cargar_archivo(self):
        """Abre un diálogo para seleccionar un archivo"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[
                ("Todos los archivos", "*.*"),
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp *.tiff *.webp"),
                ("Documentos PDF", "*.pdf"),
                ("Documentos Office", "*.docx *.xlsx *.pptx"),
                ("Documentos ODT", "*.odt *.ods *.odp"),
                ("Documentos de texto", "*.txt *.rtf *.md"),
                ("Audio", "*.mp3 *.flac *.m4a *.wav *.ogg"),
                ("Video", "*.mp4 *.avi *.mkv *.mov"),
            ]
        )
        
        if file_path:
            self.current_file = file_path
            self.file_label.config(text=file_path, foreground="black")
            
            # Detectar tipo y obtener handler
            ext = Path(file_path).suffix
            self.file_type = obtener_tipo_archivo(ext)
            self.handler = obtener_manejador(self.file_type)
            
            self._cargar_metadatos()
            self._mostrar_info()
            self._mostrar_metadatos_editables()
    
    def _cargar_metadatos(self):
        """Carga los metadatos del archivo actual"""
        if not self.current_file:
            return
        
        # Metadatos del sistema usando el handler
        if self.system_handler:
            system_meta = self.system_handler.cargar_metadatos(self.current_file)
            self.metadata = {'_system': obtener_metadatos_sistema(self.current_file)}
            self.metadata.update(system_meta)
        else:
            self.metadata = {'_system': obtener_metadatos_sistema(self.current_file)}
        
        # Metadatos específicos del tipo de archivo
        if self.handler:
            specific_metadata = self.handler.cargar_metadatos(self.current_file)
            self.metadata.update(specific_metadata)
    
    def _mostrar_info(self):
        """Muestra la información del archivo en el panel izquierdo"""
        if not self.current_file:
            return
        
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        
        # Título
        self.info_text.insert(tk.END, f"📄 {Path(self.current_file).name}\n", 'title')
        self.info_text.insert(tk.END, "="*50 + "\n\n", 'separator')
        
        # Mostrar todos los metadatos
        for category, data in self.metadata.items():
            if category == 'error':
                self.info_text.insert(tk.END, f"⚠️ {data}\n\n", 'error')
                continue
            
            cat_name = category.replace('_', ' ').title()
            self.info_text.insert(tk.END, f"📋 {cat_name}\n", 'category')
            self.info_text.insert(tk.END, "-"*30 + "\n", 'separator')
            
            if isinstance(data, dict):
                for key, value in data.items():
                    self.info_text.insert(tk.END, f"{key}: ", 'key')
                    self.info_text.insert(tk.END, f"{value}\n", 'value')
            else:
                self.info_text.insert(tk.END, f"{data}\n", 'value')
            
            self.info_text.insert(tk.END, "\n")
        
        # Configurar tags para formato
        self.info_text.tag_config('title', font=('Arial', 12, 'bold'), foreground='#2c3e50')
        self.info_text.tag_config('category', font=('Arial', 10, 'bold'), foreground='#3498db')
        self.info_text.tag_config('key', font=('Arial', 9, 'bold'), foreground='#34495e')
        self.info_text.tag_config('value', font=('Arial', 9), foreground='#7f8c8d')
        self.info_text.tag_config('error', font=('Arial', 9), foreground='#e74c3c')
        self.info_text.tag_config('separator', foreground='#bdc3c7')
        
        self.info_text.config(state='disabled')
    
    def _mostrar_metadatos_editables(self):
        """Muestra campos editables para metadatos que se pueden modificar"""
        # Limpiar campos anteriores
        for widget in self.metadata_frame.winfo_children():
            widget.destroy()
        self.metadata_entries.clear()
        self.system_entries.clear()
        
        row = 0
        
        # Título
        title_label = ttk.Label(self.metadata_frame, text="Campos Editables", 
                               font=('Arial', 11, 'bold'))
        title_label.grid(row=row, column=0, columnspan=2, pady=(0, 10), sticky='w')
        row += 1
        
        editable_fields = []
        system_fields = []
        info_message = None
        
        # Campos editables del sistema (siempre disponibles)
        if self.system_handler:
            system_fields = self.system_handler.obtener_campos_editables(self.metadata)
        
        if self.handler:
            if not self.handler.esta_disponible:
                info_message = self.handler.mensaje_dependencia_faltante
            else:
                editable_fields = self.handler.obtener_campos_editables(self.metadata)
        
        # Mostrar mensaje informativo si existe
        if info_message:
            info_label = ttk.Label(self.metadata_frame, 
                                  text=info_message,
                                  foreground='#666', font=('Arial', 9),
                                  wraplength=300, justify='left')
            info_label.grid(row=row, column=0, columnspan=2, pady=10, sticky='w')
            row += 1
        
        # Mostrar campos editables del tipo de archivo específico
        if editable_fields:
            type_label = ttk.Label(self.metadata_frame, 
                                   text=f"📄 Metadatos del archivo ({self.file_type.upper() if self.file_type else 'Archivo'})",
                                   font=('Arial', 10, 'bold'))
            type_label.grid(row=row, column=0, columnspan=2, pady=(5, 10), sticky='w')
            row += 1
            
            for field_name, current_value in editable_fields:
                label = ttk.Label(self.metadata_frame, text=f"{field_name}:")
                label.grid(row=row, column=0, sticky='w', pady=5, padx=(0, 10))
                
                entry = ttk.Entry(self.metadata_frame, width=40)
                entry.insert(0, str(current_value) if current_value and current_value != 'N/A' else '')
                entry.grid(row=row, column=1, sticky='ew', pady=5)
                
                self.metadata_entries[field_name] = entry
                row += 1
        
        # Mostrar campos editables del sistema
        if system_fields:
            # Separador visual
            ttk.Separator(self.metadata_frame, orient='horizontal').grid(
                row=row, column=0, columnspan=2, sticky='ew', pady=15)
            row += 1
            
            system_label = ttk.Label(self.metadata_frame, 
                                     text="🖥️ Metadatos del Sistema",
                                     font=('Arial', 10, 'bold'))
            system_label.grid(row=row, column=0, columnspan=2, pady=(5, 10), sticky='w')
            row += 1
            
            # Nota informativa sobre ctime
            nota_label = ttk.Label(self.metadata_frame, 
                                   text="ℹ️ Nota: 'Últ. cambio estado' (ctime) no es editable en Linux.\nSe actualiza automáticamente al modificar el archivo.",
                                   foreground='#666', font=('Arial', 8),
                                   wraplength=300, justify='left')
            nota_label.grid(row=row, column=0, columnspan=2, pady=(0, 10), sticky='w')
            row += 1
            
            for field_name, current_value in system_fields:
                label = ttk.Label(self.metadata_frame, text=f"{field_name}:")
                label.grid(row=row, column=0, sticky='w', pady=5, padx=(0, 10))
                
                entry = ttk.Entry(self.metadata_frame, width=40)
                entry.insert(0, str(current_value) if current_value and current_value != 'N/A' else '')
                entry.grid(row=row, column=1, sticky='ew', pady=5)
                
                # Añadir tooltip para permisos
                if field_name == 'Permisos':
                    hint = ttk.Label(self.metadata_frame, 
                                    text="(ej: 644, 755, 664)",
                                    foreground='#888', font=('Arial', 8))
                    hint.grid(row=row, column=1, sticky='e', padx=(0, 5))
                elif field_name in ('Modificación', 'Acceso'):
                    hint = ttk.Label(self.metadata_frame, 
                                    text="(YYYY-MM-DD HH:MM:SS)",
                                    foreground='#888', font=('Arial', 8))
                    hint.grid(row=row, column=1, sticky='e', padx=(0, 5))
                
                self.system_entries[field_name] = entry
                row += 1
        
        self.metadata_frame.columnconfigure(1, weight=1)
    
    def _guardar_metadatos(self):
        """Guarda los cambios en los metadatos"""
        if not self.current_file:
            messagebox.showwarning("Advertencia", "No hay archivo cargado")
            return
        
        if not self.metadata_entries and not self.system_entries:
            messagebox.showinfo("Información", "No hay metadatos editables para este archivo")
            return
        
        errores = []
        exitos = []
        
        try:
            # Guardar metadatos específicos del tipo de archivo
            if self.metadata_entries and self.handler and self.handler.puede_guardar():
                campos = {name: entry.get() for name, entry in self.metadata_entries.items()}
                self.handler.guardar_metadatos(self.current_file, campos)
                exitos.append("Metadatos del archivo")
        except Exception as e:
            errores.append(f"Metadatos del archivo: {str(e)}")
        
        try:
            # Guardar metadatos del sistema
            if self.system_entries and self.system_handler:
                campos_sistema = {name: entry.get() for name, entry in self.system_entries.items()}
                self.system_handler.guardar_metadatos(self.current_file, campos_sistema)
                exitos.append("Metadatos del sistema")
        except Exception as e:
            errores.append(f"Metadatos del sistema: {str(e)}")
        
        # Mostrar resultados
        if errores and exitos:
            messagebox.showwarning("Parcialmente guardado", 
                                   f"✅ Guardados:\n{'\n'.join(exitos)}\n\n❌ Errores:\n{'\n'.join(errores)}")
        elif errores:
            messagebox.showerror("Error", f"Error al guardar:\n{'\n'.join(errores)}")
        else:
            messagebox.showinfo("Éxito", "Metadatos guardados correctamente")
        
        self._recargar_archivo()
    
    def _recargar_archivo(self):
        """Recarga el archivo actual"""
        if self.current_file:
            self._cargar_metadatos()
            self._mostrar_info()
            self._mostrar_metadatos_editables()
    
    def _exportar_json(self):
        """Exporta los metadatos a un archivo JSON"""
        if not self.metadata or not self.current_file:
            messagebox.showwarning("Advertencia", "No hay metadatos para exportar")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Todos los archivos", "*.*")],
            initialfile=f"{Path(self.current_file).stem}_metadata.json"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.metadata, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Éxito", f"Metadatos exportados a:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar:\n{str(e)}")


def iniciar():
    """Inicia la aplicación"""
    root = tk.Tk()
    app = MetadataEditorApp(root)
    root.mainloop()
