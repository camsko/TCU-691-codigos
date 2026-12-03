# Anexo de documentación de las actividades con tiras LED

El proyecto reúne cinco programas que muestran cómo convertir posiciones, colores y lecturas de distancia en patrones de luz. Este anexo explica el funcionamiento de los archivos recibidos de SharePoint y propone una secuencia para preparar la actividad.

## Materiales y conexiones

Se necesita una placa Arduino compatible con los programas, cable USB y dos tiras direccionables compatibles con Adafruit NeoPixel, GRB a 800 kHz. Las variantes que incluyen avr/power.h están orientadas a placas AVR, como Uno R3 o Nano clásico. Confirma la placa y el tipo de tira antes de cargar el programa. Para la demostración de distancia, los bloques y los saltos con puntuación se utiliza además un HC-SR04.

| Conexión | Destino |
| --- | --- |
| D6 del Arduino | DIN de la primera tira |
| D7 del Arduino | DIN de la segunda tira |
| D8 del Arduino | TRIG del HC-SR04 en las variantes con sensor |
| D9 del Arduino | ECHO del HC-SR04 en las variantes con sensor |
| 5 V y GND del Arduino Uno R3 | VCC y GND del HC-SR04 |
| GND del Arduino y GND de ambas tiras | Tierra común de la fuente de las tiras |
| Positivo de la fuente de las tiras | Alimentación de ambas tiras según su tensión nominal |


## Demostración por distancia — Demo_LEDs.ino

Utiliza dos tiras de 180 LED, una roja y otra verde. El sensor mide la distancia y, por cada 20 cm, apaga un grupo adicional de 12 LED desde el inicio de ambas tiras. Al acercar el objeto, vuelven a encenderse los grupos correspondientes. El programa repite la lectura con una pausa de 100 ms.

## Bloques de colores — LEDs_juego_mate.ino

Divide cada tira de 172 LED en cuatro bloques de 43, cada uno con un color. Por cada 75 cm de distancia apaga un bloque adicional. Si pasan al menos 10 segundos sin detectar un objeto a menos de 75 cm, escoge nuevos colores. Las lecturas se realizan con pausas de 3 segundos. Las reglas originales de la actividad "mate" no están disponibles.

## Saltos básicos — LEDs_juego_saltos.ino

Enciende una sección de 20 LED en la misma posición de dos tiras de 175 LED, con un color para cada tira. Los niños saltan hacia la zona indicada por las luces. Después de una pausa de 1 segundo en Arduino AVR, apaga esa sección y escoge otra posición aleatoria. Los inicios de dos secciones consecutivas están separados al menos 30 LED.

## Saltos con configuración alternativa — LEDs_juego_saltos_variable.ino

Sigue el mismo funcionamiento del juego básico, pero ilumina secciones de 30 LED, separa sus posiciones iniciales al menos 50 LED y usa una pausa de 1,5 segundos en Arduino AVR. Estas diferencias cambian el tamaño del objetivo y el ritmo de la actividad.

## Saltos con puntuación — LEDs_juego_saltos_puntuacion.ino

La partida comienza al encender o reiniciar la placa. Muestra una sección objetivo de 30 LED y convierte la distancia medida por el sensor en una posición sobre las tiras, usando un rango de 10 a 250 cm. Si la posición coincide con el objetivo, las tiras destellan morado y aparece otro objetivo. Si pasan 5 segundos sin acierto, destellan rojo y cambian de objetivo.

Al cumplirse aproximadamente un minuto, muestra durante 15 segundos una barra con la proporción de aciertos respecto de los objetivos terminados. La primera tira usa verde y la segunda azul. Después inicia otra partida automáticamente.

## Uso educativo como juego

El propósito es que los niños jueguen y se muevan siguiendo las luces. Antes de empezar, el facilitador comprueba que las zonas iluminadas correspondan al espacio de juego y deja libre el recorrido para saltar, sin pisar las tiras ni los cables.

- Juego de saltos básico y configuración alternativa: Los niños saltan hacia la zona iluminada y buscan alcanzar la siguiente cuando cambian las luces. El reto es seguir la secuencia durante su turno. El facilitador observa los aciertos en estas dos variantes.
- Juego de saltos con puntuación: Cada niño intenta llegar saltando a la zona objetivo antes de que cambie. El sensor registra si su posición coincide con esa zona. El destello morado indica acierto y el rojo que se agotó el tiempo. Al finalizar la partida, la barra muestra la proporción de aciertos. El sensor mide la posición alcanzada; la realización del salto la observa el facilitador.
- Demostración: Como dinámica propuesta, los niños avanzan y retroceden frente al sensor para encender o apagar las luces con su movimiento. El facilitador puede plantear el reto de alcanzar una cantidad determinada de segmentos encendidos.
- Bloques de colores: Como dinámica propuesta, el facilitador señala un bloque y los niños se desplazan hasta conseguir que se apague. Esta propuesta aprovecha el comportamiento del programa las reglas originales siguen pendientes de conocer.

