import cv2
import face_recognition
import os
import numpy
from datetime import datetime

# ===================================================================
# CONFIGURACIÓN INICIAL Y CARGA DE BASE DE DATOS
# ===================================================================

# Definimos dónde buscar las fotos de referencia
ruta = 'Empleados'
mis_imagenes = []
nombres_empleados = []

# Validación: Si la carpeta no existe, la creo automáticamente para evitar errores
if not os.path.exists(ruta):
    os.makedirs(ruta)
    print(f"Carpeta '{ruta}' creada. Agrega las fotos.")

# Listo los archivos que hay dentro de la carpeta
lista_empleados = os.listdir(ruta)

print("Cargando imágenes...")
# Recorro cada archivo en la carpeta para cargarlo al sistema
for nombre in lista_empleados:
    ruta_img = f'{ruta}/{nombre}'
    imagen_actual = cv2.imread(ruta_img) # Leo la imagen
    
    if imagen_actual is None: continue # Si falla la lectura, salto a la siguiente
    
    mis_imagenes.append(imagen_actual)
    # Guardo solo el nombre del archivo sin la extensión .jpg o .png
    nombres_empleados.append(os.path.splitext(nombre)[0])

print(f"Empleados cargados: {len(nombres_empleados)}")

# ===================================================================
# FUNCIÓN DE CODIFICACIÓN (ENTRENAMIENTO)
# ===================================================================

def codificar(imagenes):
    lista_codificada = []
    
    # Proceso cada imagen cargada
    for imagen in imagenes:
        # OpenCV usa BGR, pero face_recognition necesita RGB. Convertimos:
        imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
        
        try:
            # Aquí ocurre la magia,primero extraemos las características biométricas (128 puntos)
            # El [0] es porque asumimos que hay una sola cara por foto de perfil
            codificado = face_recognition.face_encodings(imagen)[0]
            lista_codificada.append(codificado)
        except IndexError:
            print("AVISO: Una imagen no tiene rostro visible y se saltó.")
            
    return lista_codificada

# Ejecuto la función para tener las caras listas para comparar
lista_empleados_codificada = codificar(mis_imagenes) if mis_imagenes else []

# ===================================================================
# REGISTRO DE ASISTENCIA (CSV)
# ===================================================================

def registrar_ingresos(persona):
    archivo = 'registro.csv'
    
    # Si el archivo no existe, lo creo y pongo los encabezados
    if not os.path.exists(archivo):
        with open(archivo, 'w') as f:
            f.write('Nombre,Hora,Fecha\n')
    
    # Leemos el archivo primero para ver quién ya está registrado
    with open(archivo, 'r') as f:
        datos = f.read()
        
    # Solo registramos si el nombre NO está ya en el archivo
    if persona not in datos:
        with open(archivo, 'a') as f: # 'a' significa append (agregar al final)
            ahora = datetime.now()
            hora = ahora.strftime('%H:%M:%S')
            fecha = ahora.strftime('%d/%m/%Y')
            f.write(f'{persona},{hora},{fecha}\n')
            print(f"Registro exitoso: {persona}")

# ===================================================================
# BUCLE PRINCIPAL DE LA CÁMARA
# ===================================================================

# Inicializo la cámara (0, ya que es la por defecto y efectivamente donde esta mi cámara del celular)
captura = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Variables para la optimización de FPS
procesar_este_frame = True
caras_ubicaciones = []
caras_codificaciones = []
nombres_detectados = []

print("Sistema iniciado. Presiona ESC para salir.")

while True:
    # Leemos un frame de video
    exito, imagen = captura.read()
    if not exito: break

    # AQUI OPTIMIZAMOS
    # Procesar cada frame es muy pesado. Solo procesamos 1 de cada 2 (saltamos uno)
    if procesar_este_frame:
        # Reducimos la imagen a 1/4 de su tamaño para que el reconocimiento sea rápido
        img_pequena = cv2.resize(imagen, (0, 0), fx=0.25, fy=0.25)
        
        # Convertimos de nuevo a RGB para la librería
        img_pequena = cv2.cvtColor(img_pequena, cv2.COLOR_BGR2RGB)

        # Detectamos dónde hay caras en el frame actual
        caras_ubicaciones = face_recognition.face_locations(img_pequena)
        # Codificamos esas caras detectadas
        caras_codificaciones = face_recognition.face_encodings(img_pequena, caras_ubicaciones)

        nombres_detectados = []
        
        # Comparamos cada cara encontrada con nuestra lista de empleados
        for caracodif in caras_codificaciones:
            # Devuelve True/False si hay coincidencia
            coincidencias = face_recognition.compare_faces(lista_empleados_codificada, caracodif)
            # Calcula qué tan diferente es la cara (menor distancia = más parecido)
            distancias = face_recognition.face_distance(lista_empleados_codificada, caracodif)
            
            nombre = "Desconocido"
            
            # Si encontramos alguna coincidencia posible...
            if len(distancias) > 0:
                # Buscamos el índice de la distancia más pequeña (el más parecido)
                indice_coincidencia = numpy.argmin(distancias)
                
                # FILTRO DE SEGURIDAD
                # Usamos un umbral de 0.50. Si la diferencia es mayor, no confiamos en que sea él.
                if distancias[indice_coincidencia] < 0.50:
                    nombre = nombres_empleados[indice_coincidencia]
                    # Llamamos a la función para guardar en CSV
                    registrar_ingresos(nombre)
            
            nombres_detectados.append(nombre)

    # Invertimos el valor (True -> False -> True) para el siguiente ciclo
    procesar_este_frame = not procesar_este_frame

    # DIBUJAR RESULTADOS
    # Mostramos los resultados (rectángulos y nombres) en la pantalla
    for (top, right, bottom, left), nombre in zip(caras_ubicaciones, nombres_detectados):
        # Como detectamos en la imagen pequeña (1/4), multiplicamos por 4 para volver al tamaño real
        top *= 4
        right *= 4
        bottom *= 4
        left *= 4

        # Verde si lo conozco, Rojo si es desconocido
        color = (0, 255, 0) if nombre != "Desconocido" else (0, 0, 255)

        # Dibujo el marco y el fondo para el nombre
        cv2.rectangle(imagen, (left, top), (right, bottom), color, 2)
        cv2.rectangle(imagen, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
        cv2.putText(imagen, nombre, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)

    # Mostrar la ventana final
    cv2.imshow('Sistema de Asistencia', imagen)

    # Salir si presiono ESC
    if cv2.waitKey(1) == 27:
        break

# Para mas limpieza y buenas practicas liberaramos cámara y cerramos ventanas
captura.release()
cv2.destroyAllWindows()