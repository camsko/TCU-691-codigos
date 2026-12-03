#include <Adafruit_NeoPixel.h>  // Incluye la biblioteca Adafruit NeoPixel para controlar tiras LED
#include <avr/power.h>          // Incluye la biblioteca avr/power para manejar el ahorro de energía en el microcontrolador

// Definimos los pines de conexión para las tiras LED
#define PIN1 6  // Pin de datos para la tira LED 1
#define PIN2 7  // Pin de datos para la tira LED 2

// Definimos los pines de conexión para el sensor de distancia HC-SR04
#define TRIGGER_PIN 8  // Pin para enviar la señal de disparo del sensor
#define ECHO_PIN 9     // Pin para recibir el eco de la señal del sensor

// Número de LEDs por metro y longitud de las tiras LED
#define LEDS_PER_METER 60            // LEDs por metro de tira LED
#define TIRA_LENGTH_METERS 3          // Longitud de la tira LED en metros
#define NUMPIXELS (LEDS_PER_METER * TIRA_LENGTH_METERS) // Número total de LEDs en una tira

// Define el número de LEDs por segmento (20 cm por segmento)
#define SEGMENT_LENGTH_LEDS (LEDS_PER_METER / 5)  // Número de LEDs en un segmento de 20 cm (1/5 de un metro)

// Creamos objetos Adafruit_NeoPixel para controlar cada tira LED
Adafruit_NeoPixel pixels1 = Adafruit_NeoPixel(NUMPIXELS, PIN1, NEO_GRB + NEO_KHZ800); // Tira 1
Adafruit_NeoPixel pixels2 = Adafruit_NeoPixel(NUMPIXELS, PIN2, NEO_GRB + NEO_KHZ800); // Tira 2

void setup() {
  // Inicializamos las tiras LED
  pixels1.begin();  // Inicializa la tira LED 1
  pixels2.begin();  // Inicializa la tira LED 2
  
  // Inicializamos el sensor HC-SR04
  pinMode(TRIGGER_PIN, OUTPUT); // Configura el pin del trigger como salida
  pinMode(ECHO_PIN, INPUT);     // Configura el pin del eco como entrada

  // Encendemos todas las tiras LED con un color inicial
  for (int i = 0; i < NUMPIXELS; i++) {
    pixels1.setPixelColor(i, pixels1.Color(150, 0, 0));  // Configura el color rojo para la tira 1
    pixels2.setPixelColor(i, pixels2.Color(0, 150, 0));  // Configura el color verde para la tira 2
  }
  pixels1.show();  // Actualiza la tira LED 1 para mostrar los colores
  pixels2.show();  // Actualiza la tira LED 2 para mostrar los colores
}

void loop() {
  // Llamamos a la función para medir la distancia con el sensor
  long distancia = medirDistancia();

  // Calculamos el número de segmentos a inhabilitar basados en la distancia (20 cm por segmento)
  int numSegmentsToDisable = distancia / 20;

  // Apagamos los LEDs en ambas tiras simultáneamente desde el extremo opuesto (inicio de la tira)
  for (int i = 0; i < NUMPIXELS; i++) {
    if (i < numSegmentsToDisable * SEGMENT_LENGTH_LEDS) {
      pixels1.setPixelColor(i, 0); // Apaga el LED en la tira 1
      pixels2.setPixelColor(i, 0); // Apaga el LED en la tira 2
    } else {
      pixels1.setPixelColor(i, pixels1.Color(150, 0, 0));  // Enciende el LED en color rojo para la tira 1
      pixels2.setPixelColor(i, pixels2.Color(0, 150, 0));  // Enciende el LED en color verde para la tira 2
    }
  }

  // Mostramos los cambios en ambas tiras LED
  pixels1.show();  // Actualiza la tira LED 1
  pixels2.show();  // Actualiza la tira LED 2

  // Pausa entre ciclos para evitar actualizaciones demasiado rápidas
  delay(100); // Pausa de 100 milisegundos
}

// Función para medir la distancia utilizando el sensor HC-SR04
long medirDistancia() {
  digitalWrite(TRIGGER_PIN, LOW);           // Aseguramos que el pin del trigger está en LOW
  delayMicroseconds(2);                     // Esperamos 2 microsegundos
  digitalWrite(TRIGGER_PIN, HIGH);          // Enviamos un pulso HIGH al pin del trigger
  delayMicroseconds(10);                    // Esperamos 10 microsegundos
  digitalWrite(TRIGGER_PIN, LOW);           // Terminamos el pulso LOW

  long duracion = pulseIn(ECHO_PIN, HIGH);  // Medimos la duración del pulso HIGH en el pin del eco
  long distancia = duracion * 0.034 / 2;    // Calculamos la distancia en centímetros (velocidad del sonido = 0.034 cm/µs, y dividimos por 2 para la ida y vuelta)

  return distancia;  // Retornamos la distancia medida
}
