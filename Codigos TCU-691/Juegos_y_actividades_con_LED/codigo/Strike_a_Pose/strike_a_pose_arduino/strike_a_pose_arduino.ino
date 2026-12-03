/*
 * Strike a Pose — firmware del periférico Arduino
 * ------------------------------------------------
 * La laptop posee TODA la lógica del juego. Este sketch es un periférico pasivo:
 *   - Renderiza lo que la laptop le indica en dos barras LED de temporizador.
 *   - Transmite la distancia ultrasónica de vuelta a la laptop.
 * La lógica del juego está en la laptop. El dibujo usa millis(); pulseIn puede esperar hasta 30 ms.
 * Consultar docs/ANEXO_DOCUMENTACION_STRIKE_A_POSE.md desde la carpeta del proyecto.
 *
 * Protocolo serial (115200 baudios, líneas ASCII, terminadas en '\n')
 *   Laptop -> Arduino:
 *     T<porcentaje>  fijar llenado del temporizador 0..100, el llenado crece hacia el niño             ej. "T45"
 *     H              destello breve de color acierto (predeterminado verde)
 *     M              destello breve de color fallo (predeterminado rojo)
 *     Z<n>           mostrar banda de zona objetivo: Z1, Z2 ; Z0 borra la banda
 *     C              apagar todos los LEDs (temporizador 0, zona 0, sin destello)
 *   Arduino -> Laptop:
 *     D<cm>          distancia más reciente en cm, transmitida ~cada 100 ms. D-1 = sin eco / fuera de rango
 */

#include <Adafruit_NeoPixel.h>

// -------------------- Pines (mantener del sketch original) --------------------
#define PIN1        6      // datos de tira LED 1
#define PIN2        7      // datos de tira LED 2
#define TRIGGER_PIN 8      // trigger HC-SR04
#define ECHO_PIN    9      // echo HC-SR04

// -------------------- LEDs --------------------
#define NUMPIXELS   175

Adafruit_NeoPixel pixels1(NUMPIXELS, PIN1, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel pixels2(NUMPIXELS, PIN2, NEO_GRB + NEO_KHZ800);

// -------------------- Colores configurables (ajustar en el gimnasio) --------------------
// Predeterminados: verde acierto / amarillo temporizador / rojo fallo. Mantenidos en sincronía con la configuración de la laptop.
uint8_t TIMER_R = 255, TIMER_G = 200, TIMER_B = 0;   // amarillo
uint8_t HIT_R   = 0,   HIT_G   = 220, HIT_B   = 0;   // verde
uint8_t MISS_R  = 220, MISS_G  = 0,   MISS_B  = 0;   // rojo
uint8_t ZONE_R  = 0,   ZONE_G  = 90,  ZONE_B  = 200; // banda de zona azul (distinto del amarillo)

// -------------------- Dirección de llenado del temporizador --------------------
// La barra de cuenta regresiva se llena HACIA la posición del niño (las luces "llegan"
// al jugador). Por defecto se asume que el niño está al extremo de índice alto de las
// tiras, por lo que el llenado crece desde el píxel 0 hacia afuera. Si en tu instalación
// física llena en la dirección equivocada, cambiar esto a false.
const bool FILL_TOWARD_HIGH_INDEX = true;

// -------------------- Temporización --------------------
const unsigned long READ_INTERVAL_MS  = 100;   // controlar las lecturas ultrasónicas (pulseIn puede bloquearse)
const unsigned long FLASH_MS          = 600;   // duración del destello de acierto/fallo
const unsigned long RENDER_INTERVAL_MS = 30;   // cadencia de actualización de LEDs

// -------------------- Mapeo de distancia ultrasónica -> banda LED --------------------
// Zonas del Modo 2: Zona 1 = 1-2 m, Zona 2 = 2-3 m. Distancia mínima válida 1 m.
// La visualización de banda mapea el rango 100..300 cm a lo largo de toda la tira.
const int  BAND_MIN_CM = 100;
const int  BAND_MAX_CM = 300;
const int  ZONE1_CM_LO = 100, ZONE1_CM_HI = 200;
const int  ZONE2_CM_LO = 200, ZONE2_CM_HI = 300;
const unsigned long ECHO_TIMEOUT_US = 30000UL;  // ~5 m de viaje de ida y vuelta

// -------------------- Estado (establecido por la laptop) --------------------
int  timerPercent = 0;     // 0..100, el llenado crece hacia el niño (ver FILL_TOWARD_HIGH_INDEX)
int  zoneBand     = 0;     // 0 ninguna, 1, 2

enum FlashState { FLASH_NONE, FLASH_HIT, FLASH_MISS };
FlashState flash      = FLASH_NONE;
unsigned long flashEnd = 0;

// -------------------- Temporizadores --------------------
unsigned long lastRead   = 0;
unsigned long lastRender = 0;

// -------------------- Buffer de línea serial --------------------
char    lineBuf[16];
uint8_t lineLen = 0;

// -------------------- Medición de distancia (reutilizada del sketch original) --------------------
long medirDistanciaCm() {
  digitalWrite(TRIGGER_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIGGER_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIGGER_PIN, LOW);

  unsigned long dur = pulseIn(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
  if (dur == 0) return -1;                 // sin eco
  return (long)(dur * 0.034 / 2.0);        // velocidad del sonido -> cm
}

int mapCmToIndex(int cm) {
  if (cm < BAND_MIN_CM) cm = BAND_MIN_CM;
  if (cm > BAND_MAX_CM) cm = BAND_MAX_CM;
  long idx = (long)(cm - BAND_MIN_CM) * (NUMPIXELS - 1L) / (BAND_MAX_CM - BAND_MIN_CM);
  return (int)idx;
}

// -------------------- Manejo de comandos serial --------------------
void handleLine(char *s, uint8_t len) {
  if (len == 0) return;
  char cmd = s[0];
  switch (cmd) {
    case 'T': {                              // fijar porcentaje de llenado del temporizador
      int pct = atoi(s + 1);
      if (pct < 0) pct = 0;
      if (pct > 100) pct = 100;
      timerPercent = pct;
      break;
    }
    case 'H':                                // destello de acierto
      flash = FLASH_HIT;
      flashEnd = millis() + FLASH_MS;
      break;
    case 'M':                                // destello de fallo
      flash = FLASH_MISS;
      flashEnd = millis() + FLASH_MS;
      break;
    case 'Z': {                              // banda de zona
      int z = atoi(s + 1);
      if (z < 0) z = 0;
      if (z > 2) z = 2;
      zoneBand = z;
      break;
    }
    case 'C':                                // limpiar todo
      timerPercent = 0;
      zoneBand = 0;
      flash = FLASH_NONE;
      break;
    default:
      break;                                 // ignorar desconocidos
  }
}

void readSerial() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      lineBuf[lineLen] = '\0';
      handleLine(lineBuf, lineLen);
      lineLen = 0;
    } else if (lineLen < sizeof(lineBuf) - 1) {
      lineBuf[lineLen++] = c;
    } else {
      lineLen = 0;                           // desbordamiento -> descartar línea basura
    }
  }
}

// -------------------- Renderizado --------------------
void setBoth(int i, uint8_t r, uint8_t g, uint8_t b) {
  uint32_t c = pixels1.Color(r, g, b);
  pixels1.setPixelColor(i, c);
  pixels2.setPixelColor(i, c);
}

void renderFrame() {
  // El destello anula el renderizado normal hasta que expira.
  if (flash != FLASH_NONE) {
    if (millis() < flashEnd) {
      uint8_t r = (flash == FLASH_HIT) ? HIT_R : MISS_R;
      uint8_t g = (flash == FLASH_HIT) ? HIT_G : MISS_G;
      uint8_t b = (flash == FLASH_HIT) ? HIT_B : MISS_B;
      for (int i = 0; i < NUMPIXELS; i++) setBoth(i, r, g, b);
      pixels1.show();
      pixels2.show();
      return;
    } else {
      flash = FLASH_NONE;                    // expirado -> continuar con renderizado normal
    }
  }

  // Limpiar el cuadro.
  for (int i = 0; i < NUMPIXELS; i++) setBoth(i, 0, 0, 0);

  // Llenado del temporizador primero. Crece hacia el niño para que las luces "lleguen" al jugador.
  int onCount = (int)((long)timerPercent * NUMPIXELS / 100L);
  if (FILL_TOWARD_HIGH_INDEX) {
    for (int i = 0; i < onCount && i < NUMPIXELS; i++) setBoth(i, TIMER_R, TIMER_G, TIMER_B);
  } else {
    for (int i = NUMPIXELS - onCount; i < NUMPIXELS; i++) {
      if (i >= 0) setBoth(i, TIMER_R, TIMER_G, TIMER_B);
    }
  }

  // Banda de zona dibujada AL FINAL, encima del temporizador. Como siempre gana sus píxeles,
  // el marcador azul permanece sólido y nunca parpadea contra el llenado amarillo.
  if (zoneBand == 1 || zoneBand == 2) {
    int lo = (zoneBand == 1) ? ZONE1_CM_LO : ZONE2_CM_LO;
    int hi = (zoneBand == 1) ? ZONE1_CM_HI : ZONE2_CM_HI;
    int a = mapCmToIndex(lo);
    int b = mapCmToIndex(hi);
    for (int i = a; i <= b && i < NUMPIXELS; i++) setBoth(i, ZONE_R, ZONE_G, ZONE_B);
  }

  pixels1.show();
  pixels2.show();
}

// -------------------- Arduino --------------------
void setup() {
  Serial.begin(115200);

  pixels1.begin();
  pixels2.begin();

  pinMode(TRIGGER_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  for (int i = 0; i < NUMPIXELS; i++) setBoth(i, 0, 0, 0);
  pixels1.show();
  pixels2.show();
}

void loop() {
  unsigned long now = millis();

  // (a) parsear comandos serial entrantes
  readSerial();

  // (b) leer el ultrasónico a intervalos controlados y transmitir de vuelta
  if (now - lastRead >= READ_INTERVAL_MS) {
    lastRead = now;
    long cm = medirDistanciaCm();
    Serial.print('D');
    Serial.println(cm);
  }

  // (c)/(d) actualizar el estado LED a una cadencia de actualización constante
  if (now - lastRender >= RENDER_INTERVAL_MS) {
    lastRender = now;
    renderFrame();
  }
}
