# Anexo a la documentación del Robot seguidor de línea

**Nota sobre el encabezado.** En las páginas 4 a 8 del PDF, donde dice "Prototipo de luces LED 2024", debe leerse "Robot seguidor de línea". 

## Materiales y conexiones

El manual especifica un Arduino Nano, dos módulos TCRT5000 con salida digital, un L298N, dos motores de corriente continua con ruedas, un chasis con rueda loca, batería, protoboard y cables. Los dos programas usan las funciones estándar de Arduino.

| Señal | Arduino Nano | Destino |
| --- | --- | --- |
| Sensor izquierdo | D11 | Salida digital del TCRT5000 izquierdo |
| Sensor derecho | D10 | Salida digital del TCRT5000 derecho |
| Motor izquierdo A | D9, D8, D7 | ENA, IN1, IN2 del L298N, respectivamente |
| Motor derecho B | D6, D5, D4 | ENB, IN3, IN4 del L298N, respectivamente |

D9 y D6 controlan la potencia mediante PWM. Los sensores comparten 5 V y GND con el Arduino. Une la tierra del Arduino, del controlador y de la alimentación de los motores. Para la conexión de alimentación autónoma, consulta el diagrama del manual y comprueba que la fuente sea adecuada para la placa y los motores. La batería no se conecta directamente al pin de 5 V.

## Cómo se mueve el robot

Al arrancar, `setup()` configura las entradas de sensor y las salidas de motor. En cada vuelta de `loop()` se leen los dos sensores. Ambos programas esperan **LOW en blanco** y **HIGH en negro**.

| Izquierdo | Derecho | Acción |
| --- | --- | --- |
| Blanco | Blanco | Avanzar. Esta lectura también puede darse si se pierde la línea en una superficie blanca. |
| Blanco | Negro | Girar a la derecha. |
| Negro | Blanco | Girar a la izquierda. |
| Negro | Negro | Detener ambos motores. |

## Variante 1 del código

[seguidor.ino](tcu_codigos/Seguidor/seguidor.ino) mantiene ambas ruedas avanzando. En una curva, las funciones `girarDerechaDiferencial()` y `girarIzquierdaDiferencial()` reducen el PWM de la rueda interior y aumentan el de la exterior. En línea recta, `avanzar()` usa PWM 160 en ambas ruedas. En un giro, la exterior recibe 190 y la interior 80. Los valores son órdenes PWM de 0 a 255, no velocidades medidas.

## Variante 2 del código

[Seguidor_2.ino](tcu_codigos/Seguidor/Seguidor_2.ino) usa PWM 150 en ambas ruedas al avanzar. Las funciones `girarDerechaPivote()` y `girarIzquierdaPivote()` mandan PWM 0 a la rueda interior y 120 a la exterior. El código no invierte ninguna rueda durante el giro.

Para una primera comparación se propone empezar con el giro diferencial y luego probar el pivote en la misma pista. La documentación disponible no identifica una variante oficial ni aporta resultados comparativos. `detener()` pone a cero el PWM de ambos motores en las dos variantes.


## Registro de cambios

- Corrección de los encabezados del manual. 
- Creación de tabla de conexiones y lecturas de sensores. 
- Descripción por separado de las 2 variantes, incluido el PWM de cada variante.
