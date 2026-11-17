#include <Adafruit_NeoPixel.h>

// -------------------- Pines --------------------
#define PIN1 6
#define PIN2 7

#define TRIGGER_PIN 8
#define ECHO_PIN    9

// -------------------- LEDs --------------------
#define NUMPIXELS       175
#define SECTION_LENGTH  30
#define MIN_DISTANCE_LEDS 50

Adafruit_NeoPixel pixels1(NUMPIXELS, PIN1, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel pixels2(NUMPIXELS, PIN2, NEO_GRB + NEO_KHZ800);

// -------------------- Juego --------------------
const unsigned long GAME_MS   = 60000UL;  // 1 minuto
const unsigned long ROUND_MS  = 5000UL;   // 5 s por objetivo
const unsigned long FEEDBACK_MS = 600UL;  // tiempo color feedback
const unsigned long RESULT_MS = 15000UL;

// Rango físico (ajusta a tu espacio)
const int MIN_CM = 10;
const int MAX_CM = 250;

// Colores especiales
uint32_t MORADO_SAPRISSA;
uint32_t ROJO_FALLO;

int lastStart = -MIN_DISTANCE_LEDS;

unsigned long gameStart  = 0;
unsigned long roundStart = 0;

int attempts = 0;
int hits     = 0;

bool hitThisRound = false;

int targetStart = 0;
uint32_t targetColor1 = 0;
uint32_t targetColor2 = 0;

// -------------------- Utilidades --------------------
void clearAll() {
  for (int i = 0; i < NUMPIXELS; i++) {
    pixels1.setPixelColor(i, 0);
    pixels2.setPixelColor(i, 0);
  }
}

uint32_t randomColor(Adafruit_NeoPixel &px) {
  return px.Color(random(0, 256), random(0, 256), random(0, 256));
}

void fillAll(uint32_t c1, uint32_t c2) {
  for (int i = 0; i < NUMPIXELS; i++) {
    pixels1.setPixelColor(i, c1);
    pixels2.setPixelColor(i, c2);
  }
  pixels1.show();
  pixels2.show();
}

long medirDistanciaCm() {
  digitalWrite(TRIGGER_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIGGER_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIGGER_PIN, LOW);

  unsigned long dur = pulseIn(ECHO_PIN, HIGH, 30000UL);
  if (dur == 0) return -1;
  return (long)(dur * 0.034 / 2.0);
}

int distanceToLedIndex(long cm) {
  if (cm < MIN_CM) cm = MIN_CM;
  if (cm > MAX_CM) cm = MAX_CM;
  long idx = (cm - MIN_CM) * (NUMPIXELS - 1L) / (MAX_CM - MIN_CM);
  return (int)idx;
}

bool isHitDistance(long cm) {
  if (cm < 0) return false;
  int led = distanceToLedIndex(cm);
  return (led >= targetStart) && (led < targetStart + SECTION_LENGTH);
}

void newTarget() {
  int start;
  do {
    start = random(0, NUMPIXELS - SECTION_LENGTH);
  } while (abs(start - lastStart) < MIN_DISTANCE_LEDS);

  lastStart = start;
  targetStart = start;
  targetColor1 = randomColor(pixels1);
  targetColor2 = randomColor(pixels2);
  hitThisRound = false;
}

void drawTarget() {
  clearAll();
  for (int i = 0; i < SECTION_LENGTH; i++) {
    int p = targetStart + i;
    pixels1.setPixelColor(p, targetColor1);
    pixels2.setPixelColor(p, targetColor2);
  }
  pixels1.show();
  pixels2.show();
}

void showProgress(float ratio) {
  if (ratio < 0) ratio = 0;
  if (ratio > 1) ratio = 1;

  int onCount = (int)(ratio * NUMPIXELS + 0.5f);
  clearAll();

  for (int i = 0; i < onCount; i++) {
    pixels1.setPixelColor(i, pixels1.Color(0, 180, 0));
    pixels2.setPixelColor(i, pixels2.Color(0, 0, 180));
  }

  pixels1.show();
  pixels2.show();
}

void resetGame() {
  attempts = 0;
  hits = 0;
  gameStart = millis();
  roundStart = millis();
  newTarget();
  drawTarget();
}

// -------------------- Arduino --------------------
void setup() {
  pixels1.begin();
  pixels2.begin();

  pinMode(TRIGGER_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);

  randomSeed(analogRead(A0));

  MORADO_SAPRISSA = pixels1.Color(128, 0, 128);
  ROJO_FALLO      = pixels1.Color(255, 0, 0);

  clearAll();
  pixels1.show();
  pixels2.show();

  resetGame();
}

void loop() {
  unsigned long now = millis();

  // Fin del minuto
  if (now - gameStart >= GAME_MS) {
    float ratio = (attempts > 0) ? (float)hits / (float)attempts : 0.0f;
    showProgress(ratio);
    delay(RESULT_MS);
    resetGame();
    return;
  }

  // Revisión de acierto
  long cm = medirDistanciaCm();
  if (!hitThisRound && isHitDistance(cm)) {
    hitThisRound = true;
    hits++;

    // Feedback MORADO (acierto)
    fillAll(MORADO_SAPRISSA, MORADO_SAPRISSA);
    delay(FEEDBACK_MS);

    newTarget();
    drawTarget();
    attempts++;
    roundStart = now;
    return;
  }

  // Fallo por tiempo
  if (now - roundStart >= ROUND_MS) {
    // Feedback ROJO (fallo)
    fillAll(ROJO_FALLO, ROJO_FALLO);
    delay(FEEDBACK_MS);

    attempts++;
    newTarget();
    drawTarget();
    roundStart = now;
  }

  delay(40);
}
