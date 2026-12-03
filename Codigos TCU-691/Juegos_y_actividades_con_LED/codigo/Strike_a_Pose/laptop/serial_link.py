"""
Enlace serial al periférico Arduino. Envía comandos T/H/M/Z/C y lee la
distancia D<cm> transmitida en un hilo de fondo. Degrada graciosamente: si el puerto
no se puede abrir (sin hardware disponible), el juego igual funciona -- los comandos LED
son no-ops y la distancia se lee como -1 a menos que se simule con el teclado.
"""

import threading
import time

try:
    import serial  # pyserial
except ImportError:
    serial = None


class SerialLink:
    def __init__(self, port, baud=115200):
        self.port = port
        self.baud = baud
        self._ser = None
        self.connected = False
        self._distance = -1
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._reader = None

    def open(self):
        if serial is None:
            print("[serial] pyserial not installed -- running without Arduino.")
            return False
        try:
            self._ser = serial.Serial(self.port, self.baud, timeout=0.2)
            time.sleep(2.0)  # permitir que el Arduino se reinicie después de abrir el puerto
            self.connected = True
            self._reader = threading.Thread(target=self._read_loop, daemon=True)
            self._reader.start()
            print(f"[serial] connected on {self.port} @ {self.baud}")
            return True
        except Exception as e:  # noqa: BLE001 - want to keep running for the demo
            print(f"[serial] could not open {self.port}: {e} -- running without Arduino.")
            self.connected = False
            return False

    # ---- Laptop -> Arduino ----
    def _send(self, line):
        if not self.connected or self._ser is None:
            return
        try:
            self._ser.write((line + "\n").encode("ascii"))
        except Exception as e:  # noqa: BLE001
            print(f"[serial] write failed: {e}")
            self.connected = False

    def set_timer(self, percent):
        self._send(f"T{int(max(0, min(100, percent)))}")

    def flash_hit(self):
        self._send("H")

    def flash_miss(self):
        self._send("M")

    def set_zone(self, n):
        self._send(f"Z{int(n)}")

    def clear(self):
        self._send("C")

    # ---- Arduino -> Laptop ----
    def _read_loop(self):
        buf = b""
        while not self._stop.is_set():
            try:
                data = self._ser.read(64)
            except Exception:  # noqa: BLE001
                break
            if not data:
                continue
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if line.startswith(b"D"):
                    try:
                        cm = int(line[1:])
                        with self._lock:
                            self._distance = cm
                    except ValueError:
                        pass

    @property
    def distance(self):
        with self._lock:
            return self._distance

    def set_distance_sim(self, cm):
        """Anular la distancia desde el teclado cuando no hay sensor conectado."""
        with self._lock:
            self._distance = cm

    def close(self):
        self._stop.set()
        try:
            self.clear()
        except Exception:  # noqa: BLE001
            pass
        if self._ser is not None:
            try:
                self._ser.close()
            except Exception:  # noqa: BLE001
                pass
