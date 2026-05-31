#include <DHT.h>

#define DHTPIN 2
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

// Θα στέλνει δεδομένα κάθε 10 δευτερόλεπτα
unsigned long previousMillis = 0;
const unsigned long interval = 10000;

void setup() {
  Serial.begin(9600);
  dht.begin();

  delay(2000); // μικρή καθυστέρηση για να ξεκινήσει σωστά ο DHT11
}

void loop() {
  unsigned long currentMillis = millis();

  if (currentMillis - previousMillis >= interval) {
    previousMillis = currentMillis;

    float humidity = dht.readHumidity();
    float temperature = dht.readTemperature(); // Celsius

    if (isnan(humidity) || isnan(temperature)) {
      Serial.println("{\"error\":\"DHT11 read failed\"}");
      return;
    }

    float heatIndex = dht.computeHeatIndex(temperature, humidity, false);
    // false σημαίνει ότι η θερμοκρασία είναι σε Celsius

    Serial.print("{\"temperature\":");
    Serial.print(temperature, 2);

    Serial.print(",\"humidity\":");
    Serial.print(humidity, 2);

    Serial.print(",\"heatIndex\":");
    Serial.print(heatIndex, 2);

    Serial.println("}");
  }
}