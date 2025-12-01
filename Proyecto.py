import cv2
import face_recognition
import os
import numpy
from datetime import datetime

# ================================
#   CONFIGURACIÓN Y CARGA
# ================================
ruta = 'Empleados'
mis_imagenes = []
nombres_empleados = []

# Crear carpeta si no existe
if not os.path.exists(ruta):
    os.makedirs(ruta)
    print(f"Carpeta '{ruta}' creada. Agrega las fotos de los empleados ahí.")

lista_empleados = os.listdir(ruta)

print("Cargando imágenes de empleados...")
for nombre in lista_empleados:
    ruta_img = f'{ruta}/{nombre}'
    imagen_actual = cv2.imread(ruta_img)
    if imagen_actual is None:
        continue 
    mis_imagenes.append(imagen_actual)
    nombres_empleados.append(os.path.splitext(nombre)[0])

print(f"Empleados cargados: {len(nombres_empleados)}")

# ================================
#   CODIFICAR IMÁGENES
# ================================
def codificar(imagenes):
    lista_codificada = []
    for imagen in imagenes:
        imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
        try:
            codificado = face_recognition.face_encodings(imagen)[0]
            lista_codificada.append(codificado)
        except IndexError:
            print("AVISO: No se detectó rostro en una imagen de la base de datos.")
    return lista_codificada

if mis_imagenes:
    lista_empleados_codificada = codificar(mis_imagenes)
else:
    lista_empleados_codificada = []
    print("No hay imágenes para procesar en la carpeta Empleados.")

# ================================
#   REGISTRAR INGRESOS
# ================================
def registrar_ingresos(persona):
    archivo = 'registro.csv'
    if not os.path.exists(archivo):
        with open(archivo, 'w') as f:
            f.write('Nombre,Hora,Fecha\n')

    with open(archivo, 'r+') as f:
        lista_datos = f.readlines()
        nombres_registro = []
        
        # Evitar duplicados en la misma ejecución (simple)
        for linea in lista_datos:
            entry = linea.split(',')
            nombres_registro.append(entry[0])

        if persona not in nombres_registro:
            ahora = datetime.now()
            hora = ahora.strftime('%H:%M:%S')
            fecha = ahora.strftime('%d/%m/%Y')
            f.write(f'\n{persona},{hora},{fecha}')
            print(f"Registro exitoso: {persona}")

# ================================
#   CÁMARA EN VIVO (BUCLE)
# ================================
captura = cv2.VideoCapture(0, cv2.CAP_DSHOW)

print("Iniciando cámara... Presiona 'ESC' para salir.")

while True:
    exito, imagen = captura.read()
    if not exito:
        print("No se pudo acceder a la cámara.")
        break

    # Reducimos la imagen a 1/4 de tamaño para que el reconocimiento sea rápido
    img_pequena = cv2.resize(imagen, (0, 0), fx=0.25, fy=0.25)
    img_pequena = cv2.cvtColor(img_pequena, cv2.COLOR_BGR2RGB)

    if len(lista_empleados_codificada) > 0:
        # Detectar rostros en el frame actual
        cara_captura = face_recognition.face_locations(img_pequena)
        cara_captura_codificada = face_recognition.face_encodings(img_pequena, cara_captura)

        for caracodif, caraubic in zip(cara_captura_codificada, cara_captura):
            coincidencias = face_recognition.compare_faces(lista_empleados_codificada, caracodif)
            distancias = face_recognition.face_distance(lista_empleados_codificada, caracodif)
            
            indice_coincidencia = numpy.argmin(distancias) if len(distancias) > 0 else None

            # Umbral de coincidencia (0.6 es el estándar, bajarlo a 0.5 es más estricto)
            if indice_coincidencia is not None and distancias[indice_coincidencia] < 0.6:
                nombre = nombres_empleados[indice_coincidencia]
                
                # Escalar coordenadas x4 (porque redujimos la imagen)
                y1, x2, y2, x1 = caraubic
                y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4

                # Dibujar rectángulo y nombre
                cv2.rectangle(imagen, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.rectangle(imagen, (x1, y2 - 35), (x2, y2), (0, 255, 0), cv2.FILLED)
                cv2.putText(imagen, nombre, (x1 + 6, y2 - 6), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 2)
                
                registrar_ingresos(nombre)
            else:
                # Desconocido
                y1, x2, y2, x1 = caraubic
                y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
                cv2.rectangle(imagen, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(imagen, "Desconocido", (x1 + 6, y2 - 6), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 2)

    cv2.imshow("Sistema de Asistencia", imagen)

    # Esperar 1ms. Si se presiona ESC (código 27), salir.
    if cv2.waitKey(1) == 27:
        break

captura.release()
cv2.destroyAllWindows()