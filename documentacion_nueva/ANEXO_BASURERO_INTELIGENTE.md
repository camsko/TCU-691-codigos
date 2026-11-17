# Anexo de la documentación del Basurero inteligente

## Materiales y conexiones

El libro especifica un Arduino Uno, un HC-SR04, un servo SG90, un DFPlayer Mini, una bocina y cables. Para reproducir el mensaje se necesita además una microSD con una pista que corresponda a la orden `play(1)`. E El código incluye `SoftwareSerial`, `Servo` y `DFRobotDFPlayerMini`.

| Señal | Según el libro, pp. 35–37 | Según el programa guardado |
| --- | --- | --- |
| HC-SR04 TRIG |  Arduino D7 | D7 |
| HC-SR04 ECHO | Arduino D8 | D8 |
| Señal del servo | Arduino D11 | D11 |
| DFPlayer RX | Arduino D2, salida TX | D2 |
| DFPlayer TX | Arduino D3, entrada RX | Declara D3 como `PIN_MP3_RX`, pero inicializa la recepción en D8 (IMPORTANTE)|

IMPORTANTE: La línea actual en el código es `SoftwareSerial mp3Serial(PIN_ECHO, PIN_MP3_TX);`. Es recomendado cambiar la línea por `SoftwareSerial mp3Serial(PIN_MP3_RX, PIN_MP3_TX);`. De ese modo la recepción usaría D3 y D8 quedaría para ECHO, puesto que en este momento, si se sigue el cableado descrito en el libro, el DFPlayer no estaría recibiendo la señal correctamente.

Otro punto: Hace falta localizarla pista de audio.

## Funcionamiento del programa

1. `setup()` inicia la comunicación USB y la del DFPlayer a 9600 baudios, coloca el servo en 5° y fija el volumen a 30 si la inicialización del reproductor tiene éxito.
2. `loop()` envía un pulso de 10 µs por TRIG, mide la duración del eco con `pulseIn()` y la convierte a centímetros dividiéndola por 58,2. El resultado se guarda como entero.
3. Con una lectura **menor de 4 cm**, `STATE_ALERT` mueve el servo a 100°, solicita la pista 1, espera 5 segundos y devuelve el servo a 5°. Con **4 cm o más**, `STATE_WAIT` deja el montaje en reposo.
4. El ciclo vuelve a medir después de cerrar. Durante los 5 segundos de espera no hay mediciones. Si el objeto sigue cerca, el ciclo puede repetirse. Si `pulseIn()` devuelve 0 por ausencia de eco, el programa también lo interpreta como una distancia menor de 4 cm.

El libro afirma que la tapa se cierra cuando deja de detectarse a la persona. El programa usa un tiempo fijo de 5 segundos para ordenar el cierre, independiente de si el objeto sigue presente. Si falla la inicialización del DFPlayer, el programa sigue intentando reproducir la pista en cada alerta.

## Registro de cambios

- Lista de materiales y conexiones. 
- Comparación de pines con el libro. 
- Documentación del conflicto en D8, corrección propuesta para la recepción serial del DFPlayer.
- Explicación de funcionamiento
