import cv2

# App pra conocer el indice de tu camara (Sacado de Internet)
for i in range(5):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    if cap.isOpened():
        print(f"Camara encontrada en el indice: {i}")
        cap.release()
    else:
        print(f"No hay camara en el indice: {i}")