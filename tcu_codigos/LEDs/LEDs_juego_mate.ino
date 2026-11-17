#include <Adafruit_NeoPixel.h>
#include <avr/power.h>

// Definimos los pines a los que están conectadas las tiras LED
#define PIN1 6
#define PIN2 7

// Definimos los pines para el sensor de distancia HC-SR04
#define TRIGGER_PIN 8
#define ECHO_PIN 9

// Definimos el número de LEDs por bloque y el total de LEDs en cada tira
#define LEDS_2_3_4 43
#define NUMPIXELS 172

// Creamos objetos Adafruit_NeoPixel para controlar las dos tiras LED
Adafruit_NeoPixel pixels1 = Adafruit_NeoPixel(NUMPIXELS, PIN1, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel pixels2 = Adafruit_NeoPixel(NUMPIXELS, PIN2, NEO_GRB + NEO_KHZ800);

// Arreglos para almacenar el color de cada bloque de LEDs
uint32_t colorBloques1[NUMPIXELS / LEDS_2_3_4];
uint32_t colorBloques2[NUMPIXELS / LEDS_2_3_4];
unsigned long tiempoUltimaDeteccion = 0;
const unsigned long TIEMPO_RESET = 10000; // Tiempo en milisegundos para reiniciar (10 segundos)

void setup() {
  // Inicializamos las tiras LED
  pixels1.begin();
  pixels2.begin();
  
  // Inicializamos el sensor HC-SR04
  pinMode(TRIGGER_PIN, OUTPUT); // El pin Trigger es de salida
  pinMode(ECHO_PIN, INPUT);     // El pin Echo es de entrada

  // Inicializamos los colores de los bloques de LEDs con colores aleatorios
  for (int i = 0; i < NUMPIXELS / LEDS_2_3_4; i++) {
    colorBloques1[i] = obtenerColorAleatorio();
    colorBloques2[i] = obtenerColorAleatorio();
  }
}

void loop() {
  // Medimos la distancia usando el sensor HC-SR04
  long distancia = medirDistancia();

  // Verificamos si el sensor detecta algo (si la distancia es menor al umbral)
  bool detectando = (distancia < 75); // Umbral ajustable según la aplicación

  if (detectando) {
    // Si el sensor está detectando, actualizamos el tiempo de última detección
    tiempoUltimaDeteccion = millis();
  } else if (millis() - tiempoUltimaDeteccion >= TIEMPO_RESET) {
    // Si ha pasado más de 10 segundos sin detección, reiniciamos los colores de los bloques
    for (int i = 0; i < NUMPIXELS; i += LEDS_2_3_4) {
      uint32_t color1 = obtenerColorAleatorio();
      uint32_t color2 = obtenerColorAleatorio();
      for (int j = 0; j < LEDS_2_3_4 && (i + j) < NUMPIXELS; j++) {
        colorBloques1[i / LEDS_2_3_4] = color1;
        colorBloques2[i / LEDS_2_3_4] = color2;
      }
    }
    // Actualizamos el tiempo de última detección para evitar reinicios continuos
    tiempoUltimaDeteccion = millis();
  }

  // Actualizamos el color de los LEDs según la distancia medida
  for (int i = 0; i < NUMPIXELS; i += LEDS_2_3_4) {
    if (i < (distancia / 75) * LEDS_2_3_4) {
      // Si la distancia medida está dentro del rango, apaga los LEDs en este bloque
      for (int j = 0; j < LEDS_2_3_4 && (i + j) < NUMPIXELS; j++) {
        pixels1.setPixelColor(i + j, 0); // Apagar LEDs en la tira 1
        pixels2.setPixelColor(i + j, 0); // Apagar LEDs en la tira 2
      }
    } else {
      // Si la distancia medida está fuera del rango, enciende los LEDs con el color del bloque
      for (int j = 0; j < LEDS_2_3_4 && (i + j) < NUMPIXELS; j++) {
        pixels1.setPixelColor(i + j, colorBloques1[i / LEDS_2_3_4]);
        pixels2.setPixelColor(i + j, colorBloques2[i / LEDS_2_3_4]);
      }
    }
  }

  // Actualizamos las tiras LED para mostrar los cambios
  pixels1.show();
  pixels2.show();

  // Pausa para evitar actualizar demasiado rápido
  delay(3000);
}

// Función para medir la distancia usando el sensor HC-SR04
long medirDistancia() {
  digitalWrite(TRIGGER_PIN, LOW);
  delayMicroseconds(2); // Esperamos para asegurar que el Trigger esté bajo
  digitalWrite(TRIGGER_PIN, HIGH);
  delayMicroseconds(10); // Enviamos un pulso de 10 microsegundos
  digitalWrite(TRIGGER_PIN, LOW);

  long duracion = pulseIn(ECHO_PIN, HIGH); // Medimos la duración del pulso en el pin Echo
  long distancia = duracion * 0.034 / 2; // Convertimos la duración a distancia en centímetros

  return distancia;
}

// Función para obtener un color aleatorio
uint32_t obtenerColorAleatorio() {
  int colorIndex = random(1, 10); // Genera un número aleatorio entre 1 y 9

  switch (colorIndex) {
    case 1: return pixels1.Color(255, 255, 255); // Blanco
    case 2: return pixels1.Color(0, 0, 255);     // Azul
    case 3: return pixels1.Color(255, 0, 0);     // Rojo
    case 4: return pixels1.Color(255, 255, 0);   // Amarillo
    case 5: return pixels1.Color(255, 165, 0);   // Anaranjado
    case 6: return pixels1.Color(0, 255, 255);   // Celeste
    case 7: return pixels1.Color(128, 0, 128);   // Morado
    case 8: return pixels1.Color(255, 192, 203); // Rosado
    case 9: return pixels1.Color(0, 255, 0);     // Verde
    default: return pixels1.Color(0, 0, 0);      // Apagado, en caso de error
  }
}
