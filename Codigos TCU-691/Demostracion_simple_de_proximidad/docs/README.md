# Demostración simple de proximidad

Procedencia: [ebai03/arduino_STEM_demo](https://github.com/ebai03/arduino_STEM_demo), colección de demostraciones para una feria STEM en Turrialba, Costa Rica, 2026.

## Documentación

Este README incluye la guía breve de uso.

## Código

- [simple.ino](../codigo/simple.ino)

## Explicaicón de uso breve

La demostración convierte la distancia en pitidos e indicadores y mantiene un servo oscilando. El objetivo es observar respuestas de distintas salidas.

El código usa TRIG D9, ECHO D10, LED verde D3, LED rojo D4, zumbador D8 y señal del servo D6. El servo oscila de 80° a 110°. El pitido se activa bajo 15 cm y se vuelve continuo a 5 cm o menos.

Abre codigo/simple.ino en Arduino IDE, instala Servo si la placa lo requiere, selecciona la placa y el puerto y carga. El servo usa D6 según claw.attach(6), aunque la definición SERVO_PIN del archivo esté vacía. La alimentación de los componentes debe corresponder a sus especificaciones. Pruebas físicas pendientes.
