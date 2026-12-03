#include <Adafruit_NeoPixel.h>  // Librería para controlar tiras LED NeoPixel
#include <avr/power.h>         // Librería para manejo de energía de AVR

// Definimos los pines de conexión para cada tira LED
#define PIN1 6
#define PIN2 7

// Definimos el número total de LEDs en cada tira
#define NUMPIXELS 175
// Definimos la longitud de cada sección que queremos iluminar (en LEDs)
#define SECTION_LENGTH 30
// Definimos la distancia mínima en LEDs entre secciones para evitar que se superpongan
#define MIN_DISTANCE 50

// Creamos dos objetos Adafruit_NeoPixel para manejar las dos tiras LED
Adafruit_NeoPixel pixels1 = Adafruit_NeoPixel(NUMPIXELS, PIN1, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel pixels2 = Adafruit_NeoPixel(NUMPIXELS, PIN2, NEO_GRB + NEO_KHZ800);

// Variable para recordar la última posición de inicio de una sección
int lastStart = -MIN_DISTANCE; // Inicialmente en una posición negativa para permitir la primera sección en cualquier lugar

void setup() {
  // Inicializamos las tiras LED
  pixels1.begin();
  pixels2.begin();
  
  // Apagamos todas las LEDs al inicio
  for (int i = 0; i < NUMPIXELS; i++) {
    pixels1.setPixelColor(i, 0);  // Apagamos cada LED en la tira 1
    pixels2.setPixelColor(i, 0);  // Apagamos cada LED en la tira 2
  }
  pixels1.show();  // Aplicamos el apagado en la tira 1
  pixels2.show();  // Aplicamos el apagado en la tira 2
}

void loop() {
  int start; // Variable para almacenar la posición inicial de la nueva sección
  do {
    // Generamos aleatoriamente una posición de inicio para la nueva sección
    start = random(0, NUMPIXELS - SECTION_LENGTH);
  } while (abs(start - lastStart) < MIN_DISTANCE);
  // Aseguramos que la nueva sección no esté demasiado cerca de la última sección

  // Guardamos la posición de la nueva sección para usarla en la próxima iteración
  lastStart = start;

  // Generamos colores aleatorios para ambas tiras
  uint32_t color1 = pixels1.Color(random(0, 256), random(0, 256), random(0, 256));  // Color aleatorio para la tira 1
  uint32_t color2 = pixels2.Color(random(0, 256), random(0, 256), random(0, 256));  // Color aleatorio para la tira 2

  // Apagamos todas las LEDs antes de encender las nuevas secciones
  for (int i = 0; i < NUMPIXELS; i++) {
    pixels1.setPixelColor(i, 0);  // Apagamos cada LED en la tira 1
    pixels2.setPixelColor(i, 0);  // Apagamos cada LED en la tira 2
  }

  // Encendemos una sección aleatoria en ambas tiras en la misma posición
  for (int i = 0; i < SECTION_LENGTH; i++) {
    pixels1.setPixelColor(start + i, color1);  // Encendemos la sección en la tira 1 con el color generado
    pixels2.setPixelColor(start + i, color2);  // Encendemos la sección en la tira 2 con el color generado
  }

  // Aplicamos los cambios en ambas tiras
  pixels1.show();
  pixels2.show();

  // En Arduino AVR, esta llamada devuelve una pausa fija de 1,5 segundos. Ver el anexo en docs/.
  int interval = random(1500,1000);
  delay(interval);
}
