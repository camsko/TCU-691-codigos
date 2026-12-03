# Anexo de documentación del Juego de iluminación interactiva con música

El proyecto de Yehohnathan Miranda usa nueve LED blancos, botón, pantalla LCD y zumbador para un juego de precisión. El participante intenta pulsar cuando se enciende el LED central. Este anexo reúne la información del código con las instrucciones y el diagrama del [libro de prototipos, páginas 15–17](../../../Libro/docs/Libro_de_prototipos_electronicos_resultados.pdf#page=15).

## Materiales y conexiones

El libro especifica el uso de un Arduino Uno, nueve LED blancos con nueve resistencias de 82, botón, LCD I2C de 16 × 2, zumbador pasivo, sensor de sonido opcional, protoboard y cables. 

| Elemento | Conexión de esta versión |
| --- | --- |
| Nueve LED | D2 a D10. Cada LED lleva su resistencia en serie y retorno a GND. |
| LED central | D6, dentro del grupo anterior |
| Sensor de sonido | Señal D0 del módulo a D11; alimentación y tierra según el módulo |
| Zumbador pasivo | D12 y GND |
| Botón | D13 y GND; el programa activa INPUT_PULLUP |
| LCD I2C | SDA a A4, SCL a A5, VCC a 5 V y GND a GND del Uno |

El código crea la pantalla como LiquidCrystal_I2C lcd(0x27,16,2). El sensor de sonido detecta nivel HIGH y solicita una melodía. El libro advierte que esa función puede ser inestable.

## Instalación y carga

1. Consulte el diagrama del libro y monte los componentes con la alimentación desconectada. Verifique polaridad de LED, resistencia en cada rama y tierra común.
2. El código usa la biblioteca LiquidCrystal_I2C.zip de ELECTROALL. Usted debe cargar una versión compatible con el constructor y los métodos init(), backlight(), clear() y setCursor(). La versión exacta empleada en el taller original no está registrada.
3. En Arduino IDE, instale la biblioteca ZIP mediante Programa/Sketch > Incluir biblioteca > Añadir biblioteca .ZIP. Seleccione Uno y el puerto, abre [proyecto_juego_luces.ino](../../codigo/Juego_de_iluminacion_con_musica/proyecto_juego_luces.ino), verifique y cargue.
4. Si la pantalla queda en blanco, compruebe conexiones, contraste y dirección I2C. La dirección esperada es 0x27. La dirección real debe verificarse en el módulo y ajustarse en una copia de trabajo si difiere.

## Reglas y funciones

Al iniciar, el programa dispone de 10 vidas y nivel 0. El LED activo recorre los pines 2–10. Una pulsación correcta sobre el LED central aumenta el nivel y resta 25 ms al intervalo inicial de 550 ms. Una pulsación fuera del centro resta una vida. Cada múltiplo de cinco niveles puede activar una canción.

| Función | Responsabilidad |
| --- | --- |
| setup() | Salidas de LED, botón con pull-up, LCD y sensor de sonido |
| gana_pierde() | Compara el LED activo con el central y actualiza nivel o vidas |
| pregunta_final_juego() | Comprueba si quedan cero vidas o si el intervalo llegó a 100 ms |
| aplaudir() | Detecta el sensor de sonido y solicita una melodía |
| cancion_niveles() | Escoge la reproducción al progresar o al recibirse el aplauso |
| insertar_LCD() y auxiliares | Muestran mensajes del juego |

Con los valores iniciales, 18 aciertos reducen el intervalo de 550 a 100 ms y activan el final por victoria. Al ganar o perder se entra en un bucle continuo de animación y música. Para comenzar otra partida se reinicia el Arduino. La función de aplausos solicita audio; el resultado de la pulsación sigue dependiendo del botón.

## Actividad propuesta

Como propuesta educativa, se le puede pedir a los estudiantes identificar entrada, condición y salida y predecir qué pasa al cambiar time_delay, time_sub o el número de vidas en una copia de trabajo. Conviene mostrar el montaje por partes, según el libro.

Las [páginas 55–56](../../../Libro/docs/Libro_de_prototipos_electronicos_resultados.pdf#page=55) documentan fotografías y opiniones del taller de 2024. 

