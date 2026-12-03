// Demo de sensores para Arduino. Lee un sensor de distancia ultrasónico HC-SR04,
// un sensor de temperatura/humedad DHT11, un sensor de sonido y un potenciómetro.
// La distancia controla un pitido estilo sensor de estacionamiento: cuanto más cerca esté algo, más rápido pita, hasta que está muy cerca y mantiene un tono continuo.
// Las lecturas de los sensores se imprimen en Serial en formato "KEY:VALUE" para fácil parseo por una pantalla GUI (ver gui_demo.py).
#include <DHT.h>

#define TRIG 9
#define ECHO 10
#define DHTPIN 7
#define DHT_TYPE DHT11

#define SOUND_PIN A2
#define POT_PIN   A4

#define BUZZER_PIN 8
#define BUZZER_FREQ 2000   // Hz - ~2kHz es fuerte y penetrante

// --- Pitido estilo sensor de estacionamiento ---
#define ALERT_DIST_CM 30   // comenzar a pitar cuando algo está más cerca de esto (cm)
#define SOLID_DIST_CM 5    // más cerca de esto = tono continuo (sólido)
#define BEEP_ON_MS    50   // cuánto dura cada pitido
#define MIN_GAP_MS    60   // silencio mínimo entre pitidos (en SOLID_DIST_CM)
#define MAX_GAP_MS    700  // silencio máximo entre pitidos (en ALERT_DIST_CM)

DHT dht(DHTPIN, DHT_TYPE);

float lastDist = -1;             // distancia más reciente, compartida con el buzzer
unsigned long buzzerTimer = 0;   // marca de tiempo millis() del último cambio de estado del buzzer
bool buzzerOn = false;           // ¿está sonando un pitido actualmente?

void setup() {
  Serial.begin(9600);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  dht.begin();
}

float readDistanceCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  long duration = pulseIn(ECHO, HIGH, 30000);
  return (duration == 0) ? -1 : duration * 0.034 / 2;
}

// Buzzer no bloqueante: objeto más cercano -> pitidos más rápidos, muy cerca -> tono continuo.
// Debe llamarse con la mayor frecuencia posible (cada iteración del loop) para mantener buena sincronización.
void updateBuzzer() {
  // Fuera de rango (o sin eco): permanecer en silencio.
  if (lastDist <= 0 || lastDist >= ALERT_DIST_CM) {
    if (buzzerOn) { noTone(BUZZER_PIN); buzzerOn = false; }
    return;
  }

  // Muy cerca: mantener un tono continuo.
  if (lastDist <= SOLID_DIST_CM) {
    if (!buzzerOn) { tone(BUZZER_PIN, BUZZER_FREQ); buzzerOn = true; }
    return;
  }

  // En medio: el silencio se reduce a medida que el objeto se acerca.
  unsigned long gap = map((long)lastDist, SOLID_DIST_CM, ALERT_DIST_CM,
                          MIN_GAP_MS, MAX_GAP_MS);
  unsigned long now = millis();

  if (buzzerOn) {
    // Terminar el pitido actual después de BEEP_ON_MS.
    if (now - buzzerTimer >= BEEP_ON_MS) {
      noTone(BUZZER_PIN);
      buzzerOn = false;
      buzzerTimer = now;
    }
  } else {
    // Iniciar el siguiente pitido una vez que haya transcurrido el silencio.
    if (now - buzzerTimer >= gap) {
      tone(BUZZER_PIN, BUZZER_FREQ);
      buzzerOn = true;
      buzzerTimer = now;
    }
  }
}

void loop() {
  static unsigned long lastReport = 0;
  unsigned long now = millis();

  // Leer sensores y reportar por Serial cada ~300 ms (no bloqueante).
  if (now - lastReport >= 300) {
    lastReport = now;

    // Ultrasónico
    lastDist = readDistanceCm();
    Serial.print("US:");
    Serial.println(lastDist, 0);

    // DHT11
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    Serial.print("DHT_T:"); Serial.println(isnan(t) ? -1 : t, 1);
    Serial.print("DHT_H:"); Serial.println(isnan(h) ? -1 : h, 1);

    // Sonido (analógico crudo 0-1023)
    Serial.print("SOUND:"); Serial.println(analogRead(SOUND_PIN));

    // Potenciómetro (analógico crudo 0-1023)
    Serial.print("POT:"); Serial.println(analogRead(POT_PIN));
  }

  // Ejecutar el buzzer en cada loop para sincronización suave y responsiva.
  updateBuzzer();
}
