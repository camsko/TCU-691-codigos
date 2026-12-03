# Panel de sensores

Procedencia: [ebai03/arduino_STEM_demo](https://github.com/ebai03/arduino_STEM_demo), colección de demostraciones para una feria STEM en Turrialba, Costa Rica, 2026.

## Documentación

Este README incluye la guía breve de uso.

## Código

- [arduino_STEM_demo.ino](../codigo/arduino_STEM_demo/arduino_STEM_demo.ino)
- [gui_demo.py](../codigo/gui_demo.py)

## Uso breve

La actividad muestra distancia, temperatura, humedad, sonido y potenciómetro en un panel. El objetivo es interpretar cómo varían las lecturas de sensores.

El programa Arduino usa TRIG D9, ECHO D10, DHT11 D7, sonido A2, potenciómetro A4 y zumbador D8. Necesita DHT.h. Carga codigo/arduino_STEM_demo/arduino_STEM_demo.ino con la placa y el puerto correspondientes.

La aplicación de laptop requiere Python con tkinter y pyserial. Ajusta PORT en gui_demo.py al puerto real; la copia recibida usa COM9. La velocidad es 9600 baudios. Desde la carpeta del proyecto ejecuta:

```powershell
python -m pip install pyserial
python codigo/gui_demo.py
```

Cierra el monitor serial antes de abrir el panel. ESC sale de la pantalla completa. La instalación de la biblioteca del sensor y las pruebas físicas siguen pendientes de comprobar en el equipo final.
