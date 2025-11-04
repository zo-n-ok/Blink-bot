const int buzzer = 9;
const int redLED = 8;
const int greenLED = 7;
char data;
bool isSleeping = false;

unsigned long previousMillis = 0;
const long blinkInterval = 500;
bool redState = LOW;
bool buzzerState = LOW;

void setup() {
  Serial.begin(9600);
  pinMode(buzzer, OUTPUT);
  pinMode(redLED, OUTPUT);
  pinMode(greenLED, OUTPUT);

  digitalWrite(greenLED, HIGH);
  digitalWrite(redLED, LOW);
  noTone(buzzer);
}

void loop() {
  if (Serial.available() > 0) {
    data = Serial.read();

    if (data == 'R') {  
      if (!isSleeping) {
        digitalWrite(greenLED, LOW);
        isSleeping = true;
      }
    } 
    else if (data == 'G') {
      digitalWrite(greenLED, HIGH);
      digitalWrite(redLED, LOW);
      noTone(buzzer);
      isSleeping = false;
    }
  }

  if (isSleeping) {
    unsigned long currentMillis = millis();

    if (currentMillis - previousMillis >= blinkInterval) {
      previousMillis = currentMillis;

      redState = !redState;
      digitalWrite(redLED, redState);

      buzzerState = !buzzerState;
      if (buzzerState) {
        tone(buzzer, 1000);
      } else {
        noTone(buzzer);
      }
    }
  }
}
