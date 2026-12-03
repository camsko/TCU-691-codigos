#include "SoftwareSerial.h"
#include "DFRobotDFPlayerMini.h"
#include <Servo.h>

// Pines y objetos
static const uint8_t PIN_MP3_TX = 2;  // al RX de DFPlayer
static const uint8_t PIN_MP3_RX = 3;  // al TX de DFPlayer
static const uint8_t PIN_TRIG   = 7;
static const uint8_t PIN_ECHO   = 8;
static const uint8_t PIN_SERVO  = 11;

// Control de debug: true = mensajes activados
const bool debugEnabled = false;

SoftwareSerial mp3Serial(PIN_ECHO, PIN_MP3_TX);
DFRobotDFPlayerMini player;
Servo myservo;

// FSM
enum SystemState {
  STATE_WAIT,   // espera objeto
  STATE_ALERT   // alerta
};

SystemState state   = STATE_WAIT;
const int    UMBRAL = 4;  // cm

void setup() {
  Serial.begin(9600);
  mp3Serial.begin(9600);
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  myservo.attach(PIN_SERVO);
  myservo.write(5);    // reposo al iniciar
  if (player.begin(mp3Serial)) player.volume(30);
  delay(2000);
}

void loop() {
  long tiempo = 0;
  delay(100);

  // Medición de distancia
  digitalWrite(PIN_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  tiempo = pulseIn(PIN_ECHO, HIGH);
  int distancia = tiempo / 58.2;

  // Decide estado según umbral
  if (distancia < UMBRAL) {
    if (debugEnabled)
      Serial.println("DEBUG: sensor ABAJO del umbral");
    state = STATE_ALERT;
  } else {
    if (debugEnabled)
      Serial.println("DEBUG: sensor ENCIMA del umbral");
    state = STATE_WAIT;
  }

  switch (state) {
    case STATE_WAIT:
      // reposo, nada que hacer
      break;

    case STATE_ALERT:
      myservo.write(100);
      if (debugEnabled)
        Serial.println("DEBUG: alerta – servo a 100°");
      player.play(1);
      delay(5000);
      myservo.write(5);  // volver a reposo
      break;

    default:
      // sin acción
      break;
  }
}
