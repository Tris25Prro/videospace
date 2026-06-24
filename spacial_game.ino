// -----------------------------
// JOYSTICKS
// -----------------------------

int joy2X = A0;
int joy2Y = A1;

int joy1X = A2;
int joy1Y = A3;

// limites para detectar movimiento
int limiteAlto = 700;
int limiteBajo = 300;

void setup() {

  Serial.begin(9600);

}

void loop() {

  int y1 = analogRead(joy1X);
  int x1 = analogRead(joy1Y);

  int y2 = analogRead(joy2X);
  int x2 = analogRead(joy2Y);


  // -----------------------------
  // MOVIMIENTO JUGADOR
  // -----------------------------

  if (y1 > limiteAlto) {
    Serial.println("UP");
  }

  else if (y1 < limiteBajo) {
    Serial.println("DOWN");
  }

  if (x1 > limiteAlto) {
    Serial.println("LEFT");
  }

  else if (x1 < limiteBajo) {
    Serial.println("RIGHT");
  }


  // -----------------------------
  // DISPAROS JOYSTICK 2
  // -----------------------------

  // triple disparo
  if (y2 > limiteAlto) {
    Serial.println("TRIPLE");
  }

  // rayo laser
  else if (y2 < limiteBajo) {
    Serial.println("LASER");
  }

  // disparo normal
  if (x2 > limiteAlto) {
    Serial.println("FIRE");
  }

  // bomba
  else if (x2 < limiteBajo) {
    Serial.println("BOMB");
  }

  delay(120);
}
