// Demo simple de un buzzer y LED reactivos a la distancia, más un servo oscilante.


#include <Servo.h>

#define TRIG 9
#define ECHO 10

#define GREEN_LED 3
#define RED_LED   4
#define BUZZER_PIN 8
#define BUZZER_FREQ 2000   // Hz - fuerte y penetrante

#define SERVO_PIN

#define SERVO_MIN 80       // límite inferior del barrido (grados)
#define SERVO_MAX 110       // límite superior del barrido (grados)
#define SERVO_STEP_MS 20   // tiempo entre pasos de 1 grado (menor = más rápido)

// --- Pitido reactivo a la distancia ---
#define ALERT_DIST_CM 15
#define SOLID_DIST_CM 5
#define BEEP_ON_MS    80
#define MIN_GAP_MS    100
#define MAX_GAP_MS    700

Servo claw;

float lastDist = -1;
unsigned long buzzerTimer = 0;
bool buzzerOn = false;

int servoAngle = SERVO_MIN;
int servoDir = 1;                 // +1 abriendo, -1 cerrando
unsigned long servoTimer = 0;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  claw.attach(6);
  claw.write(servoAngle);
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

void updateBuzzer() {
  if (lastDist <= 0 || lastDist >= ALERT_DIST_CM) {
    if (buzzerOn) { noTone(BUZZER_PIN); buzzerOn = false; }
    return;
  }
  if (lastDist <= SOLID_DIST_CM) {
    if (!buzzerOn) { tone(BUZZER_PIN, BUZZER_FREQ); buzzerOn = true; }
    return;
  }
  unsigned long gap = map((long)lastDist, SOLID_DIST_CM, ALERT_DIST_CM,
                          MIN_GAP_MS, MAX_GAP_MS);
  unsigned long now = millis();
  if (buzzerOn) {
    if (now - buzzerTimer >= BEEP_ON_MS) {
      noTone(BUZZER_PIN); buzzerOn = false; buzzerTimer = now;
    }
  } else {
    if (now - buzzerTimer >= gap) {
      tone(BUZZER_PIN, BUZZER_FREQ); buzzerOn = true; buzzerTimer = now;
    }
  }
}

void updateLeds() {
  if (lastDist <= 0 || lastDist >= ALERT_DIST_CM) {
    digitalWrite(GREEN_LED, HIGH);
    digitalWrite(RED_LED, LOW);
  } else {
    digitalWrite(GREEN_LED, LOW);
    digitalWrite(RED_LED, HIGH);
  }
}

// Barrido no bloqueante entre SERVO_MIN y SERVO_MAX.
void updateServo() {
  unsigned long now = millis();
  if (now - servoTimer >= SERVO_STEP_MS) {
    servoTimer = now;
    servoAngle += servoDir;
    if (servoAngle >= SERVO_MAX) { servoAngle = SERVO_MAX; servoDir = -1; }
    if (servoAngle <= SERVO_MIN) { servoAngle = SERVO_MIN; servoDir = 1; }
    claw.write(servoAngle);
  }
}

void loop() {
  static unsigned long lastReport = 0;
  unsigned long now = millis();

  if (now - lastReport >= 300) {
    lastReport = now;
    lastDist = readDistanceCm();
    Serial.print("US:");
    Serial.println(lastDist, 0);
  }

  updateBuzzer();
  updateLeds();
  updateServo();
}
