#include <Servo.h>

// ==== CONFIGURACIÓN DE PINES ====
// Motor derecho
int mot_der_hor = 12;
int mot_der_ant_hor = 11;

// Motor izquierdo
int mot_izq_hor = 4;
int mot_izq_ant_hor = 2;

// Pines PWM (velocidad)
int vel_der = 6;
int vel_izq = 3;

// Pines de lectura de datos de acelerometro
int x_out = A3; 
int y_out = A1;
int z_out = A2; 

// ==== VARIABLES DEL SISTEMA ====

// Variables para acelerómetro
int x_analog;
int y_analog;

// Calibración
int y_centro = 340; 
int x_centro = 340;
int umbral_movimiento = 30; 

// Servos
Servo servoDerecho;
Servo servoIzquierdo;
Servo servoCabeza;

// Variables de animación
int angulo_derecho = 90;
int angulo_izquierdo = 90;
int modificador_angulo = 5; 

int angulo_cabeza = 90;
bool lim_sup = true;
int contador = 0;
int stop_mov = 0;

void setup() {
  // Configuración de pines de Motores
  pinMode(mot_der_hor, OUTPUT);
  pinMode(mot_der_ant_hor, OUTPUT);
  pinMode(mot_izq_hor, OUTPUT);
  pinMode(mot_izq_ant_hor, OUTPUT);
  pinMode(vel_der, OUTPUT);
  pinMode(vel_izq, OUTPUT);

  Serial.begin(9600);

  // Configuración de Servos
  servoDerecho.attach(9);
  servoIzquierdo.attach(5);
  servoCabeza.attach(10);

  // Posición inicial
  servoDerecho.write(90);
  servoIzquierdo.write(90);
  servoCabeza.write(180);
  
  Serial.println("WALL-E Iniciado - Calibrando...");
  delay(1000);
}

void loop() {
  // Lectura de sensores
  y_analog = analogRead(y_out);
  x_analog = analogRead(x_out);

  // ==== LÓGICA DE CONTROL ====
  
  // 1. Detección de GIRO (Eje X)
  
  if (x_analog < (x_centro - umbral_movimiento)) { 
    // === GIRO IZQUIERDA ===
    // Invertido: Rueda derecha avanza (LOW/HIGH), Izquierda atrás (HIGH/LOW)
    digitalWrite(mot_der_hor, HIGH);      // CAMBIADO
    digitalWrite(mot_der_ant_hor, LOW); // CAMBIADO
    analogWrite(vel_der, 255); 

    digitalWrite(mot_izq_hor, LOW);     // CAMBIADO
    digitalWrite(mot_izq_ant_hor, HIGH);  // CAMBIADO
    analogWrite(vel_izq, 255);
    
    Serial.println("Giro Izquierda");
    
  } else if (x_analog > (x_centro + umbral_movimiento)) {
    // === GIRO DERECHA ===
    // Invertido: Rueda izquierda avanza (LOW/HIGH), Derecha atrás (HIGH/LOW)
    digitalWrite(mot_izq_hor, HIGH);      // CAMBIADO
    digitalWrite(mot_izq_ant_hor, LOW); // CAMBIADO
    analogWrite(vel_izq, 255);

    digitalWrite(mot_der_hor, LOW);     // CAMBIADO
    digitalWrite(mot_der_ant_hor, HIGH);  // CAMBIADO
    analogWrite(vel_der, 255);
    
    Serial.println("Giro Derecha");

  } else {
    // Si NO está girando, verificamos si avanza o retrocede (Eje Y)
    
    if (y_analog > (y_centro + umbral_movimiento)) {
      // === AVANZAR ===
      // INVERTIDO: Antes esto hacía ir hacia atrás. Ahora enviamos la señal contraria.
      digitalWrite(mot_der_hor, LOW);      // CAMBIADO (Antes HIGH)
      digitalWrite(mot_izq_hor, LOW);      // CAMBIADO (Antes HIGH)
      digitalWrite(mot_der_ant_hor, HIGH); // CAMBIADO (Antes LOW)
      digitalWrite(mot_izq_ant_hor, HIGH); // CAMBIADO (Antes LOW)

      int velocidad = map(y_analog, y_centro, 450, 180, 255); 
      velocidad = constrain(velocidad, 0, 255); 

      analogWrite(vel_der, velocidad);
      analogWrite(vel_izq, velocidad);
      
      Serial.print("Adelante Vel: "); Serial.println(velocidad);

      // --- Animación de Brazos al caminar ---
      animacionCaminar();

      // --- Animación Cabeza al caminar ---
      if (angulo_cabeza >= 90) {
        angulo_cabeza--;
        lim_sup = false;
        contador = 0;
      }
      servoCabeza.write(angulo_cabeza);

    } else if (y_analog < (y_centro - umbral_movimiento)) {
      // === RETROCEDER ===
      // INVERTIDO: Antes esto hacía ir hacia adelante.
      digitalWrite(mot_der_hor, HIGH);     // CAMBIADO (Antes LOW)
      digitalWrite(mot_izq_hor, HIGH);     // CAMBIADO (Antes LOW)
      digitalWrite(mot_der_ant_hor, LOW);  // CAMBIADO (Antes HIGH)
      digitalWrite(mot_izq_ant_hor, LOW);  // CAMBIADO (Antes HIGH)

      int velocidad = map(y_analog, y_centro, 200, 180, 255);
      velocidad = constrain(velocidad, 0, 255);

      analogWrite(vel_der, velocidad);
      analogWrite(vel_izq, velocidad);
      
      Serial.println("Atras");
      
    } else {
      // === DETENIDO (STOP) ===
      digitalWrite(mot_der_hor, LOW);
      digitalWrite(mot_izq_hor, LOW);
      digitalWrite(mot_der_ant_hor, LOW); 
      digitalWrite(mot_izq_ant_hor, LOW);
      analogWrite(vel_der, 0);
      analogWrite(vel_izq, 0);

      animacionReposo();
    }
  }
  
  delay(15); 
}

// ==== FUNCIONES AUXILIARES ====

void animacionCaminar() {
  servoDerecho.write(angulo_derecho);
  servoIzquierdo.write(angulo_izquierdo);

  angulo_derecho += modificador_angulo;
  angulo_izquierdo += modificador_angulo;

  if (angulo_derecho >= 110 || angulo_derecho <= 70) {
    modificador_angulo = -modificador_angulo;
  }
}

void animacionReposo() {
  angulo_derecho = 90;
  angulo_izquierdo = 90;
  servoDerecho.write(90);
  servoIzquierdo.write(90);
  if (angulo_cabeza <= 179) {
      angulo_cabeza++;
      //lim_sup = false;
      contador = 0;
    }
  servoCabeza.write(angulo_cabeza);
  
  }
  //servoCabeza.write(angulo_cabeza);