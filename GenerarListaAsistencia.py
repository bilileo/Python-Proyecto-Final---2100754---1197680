import pandas as pd
from fpdf import FPDF
import re

# Cargar el archivo
nombre_del_archivo = 'registro.csv'

try:
    # Intentamos leer el archivo
    # Si da error de caracteres raros, cambia a encoding latin-1
    df = pd.read_csv(nombre_del_archivo, encoding='utf-8')
except FileNotFoundError:
    print(f"¡Error! No encuentro el archivo '{nombre_del_archivo}'. Revisa el nombre.")
    exit()

# Limpieza de datos

# a) Eliminamos filas que parecen archivos
# Asegura que la cadena solo tenga caracteres, no numeros
df['Nombre'] = df['Nombre'].astype(str)
df = df[~df['Nombre'].str.contains("WhatsApp", case=False, na=False)]

# Función para limpiar nombres
def limpiar_nombre(nombre):
    return re.sub(r'\s*\(\d+\)$', '', nombre).strip()

df['Nombre_Limpio'] = df['Nombre'].apply(limpiar_nombre)

# Ordenar por hora
df = df.sort_values(by='Nombre_Limpio')

# Eliminamos duplicados
lista_final = df.drop_duplicates(subset='Nombre_Limpio', keep='first')

# CLase para el generar el PDF

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'Registro de Asistencia TGED.co', 0, 1, 'C')
        self.ln(5)
        self.set_fill_color(200, 220, 255)
        self.set_font('Arial', 'B', 12)
        self.cell(90, 10, 'Nombre Completo', 1, 0, 'C', 1)
        self.cell(40, 10, 'Hora Entrada', 1, 0, 'C', 1)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

pdf = PDF()
pdf.add_page()
pdf.set_font('Arial', '', 11)

for index, row in lista_final.iterrows():
    nombre = row['Nombre_Limpio']
    hora = row['Hora']
    pdf.cell(90, 10, nombre, 1)
    pdf.cell(40, 10, str(hora), 1, 0, 'C')

nombre_salida = "Lista_Asistencia_TGED.co.pdf"
pdf.output(nombre_salida)

# String que se imprimira al crear exitosamente el archivo pdf
print(f"Se ha creado la lista de asistencia con el nombre: {nombre_salida}")