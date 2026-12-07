"""
Donanimsiz test: webcam'i sahte dron kamerasi gibi kullanir.
BOSLUK tusuna basildigi andaki kareyi yer_istasyonu_tcp.py'ye yollar.

Kullanim:
  1) Bir terminalde:  python yer_istasyonu_tcp.py
  2) Baska terminalde: python test_gonderici_kamera.py
  3) Kamera penceresine tikla, BOSLUK = gonder, Q = cikis

Gerekli: pip install opencv-python
"""
import socket
import cv2

HOST = "127.0.0.1"      # yer istasyonu ayni bilgisayarda; agdaysa onun IP'si
PORT = 5000
GPS = "39.925,32.866"
KAMERA_INDEX = 0       # acilmazsa 1 yap
JPEG_KALITE = 85        # 0-100


def gonder(kare):
    ok, buf = cv2.imencode(".jpg", kare, [cv2.IMWRITE_JPEG_QUALITY, JPEG_KALITE])
    if not ok:
        print("JPEG kodlanamadi")
        return
    foto = buf.tobytes()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((HOST, PORT))
        s.sendall(f"GPS:{GPS}\n".encode())
        s.sendall(f"LEN:{len(foto)}\n".encode())
        s.sendall(foto)
        s.close()
        print(f"Gonderildi: {len(foto)} bayt, konum {GPS}")
    except OSError as e:
        print(f"Gonderilemedi ({e}). yer_istasyonu_tcp.py calisiyor mu?")


def main():
    cap = cv2.VideoCapture(KAMERA_INDEX, cv2.CAP_DSHOW)
    for _ in range(15):      # ilk kareleri at
        cap.read()
    if not cap.isOpened():
        print("Kamera acilamadi. KAMERA_INDEX = 1 dene.")
        return
    print("BOSLUK = gonder, Q = cikis")
    while True:
        ok, kare = cap.read()
        if not ok:
            print("Kare okunamadi")
            break
        onizleme = kare.copy()
        cv2.putText(onizleme, "BOSLUK: gonder | Q: cikis", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Test gonderici", onizleme)
        tus = cv2.waitKey(1) & 0xFF
        if tus == ord(" "):
            gonder(kare)           # yazisiz, temiz kareyi yolla
        elif tus in (ord("q"), ord("Q")):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()