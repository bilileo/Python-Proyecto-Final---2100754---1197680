import pandas as pd
from fpdf import FPDF
import re
import tkinter as tk
from tkinter import filedialog, messagebox
import os

# ==========================================
# LÓGICA DE PROCESAMIENTO DE DATOS Y PDF
# ==========================================

def procesar_y_generar():
    # Obtener la ruta del archivo desde la interfaz
    archivo_entrada = entry_ruta.get()
    
    if not archivo_entrada:
        messagebox.showwarning("Atención", "Por favor, selecciona primero un archivo CSV.")
        return

    try:
        # CARGA DEL ARCHIVO CSV
        # Intentamos leer con UTF-8, si falla usamos Latin-1
        try:
            df = pd.read_csv(archivo_entrada, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(archivo_entrada, encoding='latin-1')

        # LIMPIEZA Y NORMALIZACIÓN DE DATOS
        # Aseguramos que la columna nombre sea texto y filtramos filas basura (ej. mensajes de WhatsApp)
        df['Nombre'] = df['Nombre'].astype(str)
        df = df[~df['Nombre'].str.contains("WhatsApp", case=False, na=False)]

        # Función auxiliar para quitar números duplicados al final del nombre, ej: "Juan (1)" -> "Juan"
        def limpiar_nombre(nombre):
            return re.sub(r'\s*\(\d+\)$', '', nombre).strip()

        # Aplicamos la limpieza a toda la columna
        df['Nombre_Limpio'] = df['Nombre'].apply(limpiar_nombre)
        
        # ORDENAMIENTO Y FILTRADO
        # Si existe columna 'Hora', ordenamos por llegada, si no, alfabéticamente
        if 'Hora' in df.columns:
            df = df.sort_values(by='Hora')
        else:
            df = df.sort_values(by='Nombre_Limpio')

        # Eliminamos duplicados conservando el primer registro (la hora de llegada más temprana)
        lista_final = df.drop_duplicates(subset='Nombre_Limpio', keep='first')

        # GENERACIÓN DEL REPORTE PDF
        
        # Clase personalizada que hereda de FPDF para definir encabezado y pie de página
        class PDF(FPDF):
            def header(self):
                self.set_font('Arial', 'B', 16)
                self.cell(0, 10, 'Registro de Asistencia TGED.co', 0, 1, 'C')
                self.ln(5)
                
                # Encabezados de la tabla (con color de fondo azul claro)
                self.set_fill_color(200, 220, 255)
                self.set_font('Arial', 'B', 12)
                self.cell(140, 10, 'Nombre Completo', 1, 0, 'C', 1)
                self.cell(50, 10, 'Hora Entrada', 1, 1, 'C', 1) 

            def footer(self):
                # Posición a 1.5 cm del final
                self.set_y(-15)
                self.set_font('Arial', 'I', 8)
                self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

        # Instancia y configuración inicial del PDF
        pdf = PDF()
        pdf.add_page()
        pdf.set_font('Arial', '', 11)

        # Iteramos sobre los datos filtrados para llenar la tabla
        for index, row in lista_final.iterrows():
            nombre = row['Nombre_Limpio']
            hora = row['Hora'] if 'Hora' in df.columns else '--:--'
            
            pdf.cell(140, 10, nombre, 1)
            pdf.cell(50, 10, str(hora), 1, 1, 'C') 

        # GUARDADO DEL ARCHIVO
        nombre_salida = "Lista_Asistencia_TGED.co.pdf"
        pdf.output(nombre_salida)
        
        # Feedback visual al usuario
        lbl_estado.config(text=f"¡Éxito! Archivo creado: {nombre_salida}", fg="green")

    except Exception as e:
        # Captura de errores generales para no cerrar la app inesperadamente
        print(f"Error detallado: {e}") # Útil para depuración en consola
        lbl_estado.config(text="Error al procesar el archivo", fg="red")

# ==========================================
# INTERFAZ GRÁFICA (GUI) - TKINTER
# ==========================================

def seleccionar_archivo():
    # Abre explorador de archivos nativo filtrando solo CSV
    archivo = filedialog.askopenfilename(title="Seleccionar archivo CSV", filetypes=[("Archivos CSV", "*.csv")])
    if archivo:
        entry_ruta.delete(0, tk.END)
        entry_ruta.insert(0, archivo)
        lbl_estado.config(text="Archivo cargado. Listo para generar.", fg="black")

# Configuración de la ventana principal
ventana = tk.Tk()
ventana.title("Generador de Asistencia TGED")
ventana.geometry("500x250")
ventana.config(bg="#f0f0f0")

# WIDGETS Y DISTRIBUCIÓN

# Título
tk.Label(ventana, text="Generador de Listas de Asistencia\npor Reconocimiento Facial", 
         font=("Arial", 14, "bold"), bg="#f0f0f0").pack(pady=10)

# Frame contenedor para la selección de archivo (Input + Botón Buscar)
frame_input = tk.Frame(ventana, bg="#f0f0f0")
frame_input.pack(pady=10)

entry_ruta = tk.Entry(frame_input, width=40)
entry_ruta.pack(side=tk.LEFT, padx=5)

btn_buscar = tk.Button(frame_input, text="Buscar CSV...", command=seleccionar_archivo, bg="#ddd")
btn_buscar.pack(side=tk.LEFT)

# Botón de acción principal
btn_generar = tk.Button(ventana, text="GENERAR PDF", font=("Arial", 12, "bold"), 
                        bg="#4CAF50", fg="white", command=procesar_y_generar)
btn_generar.pack(pady=20, ipadx=10, ipady=5)

# Barra de estado inferior
lbl_estado = tk.Label(ventana, text="Selecciona un archivo para comenzar", bg="#f0f0f0", fg="gray")
lbl_estado.pack()

# Loop principal de la aplicación
ventana.mainloop()