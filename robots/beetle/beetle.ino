// Beetle robot: Adafruit ESP32-S3 Feather + DRV8833 motor driver.
// The Feather makes its own Wi-Fi network and serves the phone controls
// at http://192.168.4.1. See README.md for wiring and setup.

#include <WiFi.h>
#include <WebServer.h>
#include "page.h"

// ---- Settings you may want to change ----
const char* WIFI_NAME = "Beetle";
const char* WIFI_PASSWORD = "beetle-walks";  // at least 8 characters

// If a side walks backward when you press forward, change its false to true.
const bool FLIP_RIGHT = false;
const bool FLIP_LEFT = false;

// ---- Wiring (left and right are the robot's own) ----
const int RIGHT_1 = 5;   // driver AIN1
const int RIGHT_2 = 6;   // driver AIN2
const int LEFT_1 = 9;    // driver BIN1
const int LEFT_2 = 10;   // driver BIN2
const int EYE_A = 11;
const int EYE_B = 12;

// ---- Motor behavior ----
const int MIN_POWER = 90;               // gear motors only hum below this (0-255)
const int RAMP_STEP = 10;               // power added every 10 ms, to spare the gears
const unsigned long SIGNAL_TIMEOUT = 500;  // stop if the phone goes quiet (ms)

WebServer server(80);

// Written by the web server, read by the motor task.
volatile int wantLeft = 0;
volatile int wantRight = 0;
volatile unsigned long lastCommand = 0;
bool eyesOn = true;

int toPower(int percent) {
  percent = constrain(percent, -100, 100);
  if (percent == 0) return 0;
  int power = map(abs(percent), 1, 100, MIN_POWER, 255);
  return percent > 0 ? power : -power;
}

// Speeds up gently, but stops at once. A reversal passes through zero.
int nextPower(int now, int want) {
  if (want == 0 || (now > 0 && want < 0) || (now < 0 && want > 0)) return 0;
  if (now == 0) return want > 0 ? min(want, MIN_POWER) : max(want, -MIN_POWER);
  if (abs(want) <= abs(now)) return want;
  return want > 0 ? min(now + RAMP_STEP, want) : max(now - RAMP_STEP, want);
}

void setMotor(int pin1, int pin2, int power, bool flip) {
  if (flip) power = -power;
  analogWrite(pin1, power > 0 ? power : 0);
  analogWrite(pin2, power < 0 ? -power : 0);
}

// Runs apart from the web server, so a stuck connection can't delay a stop.
void motorTask(void*) {
  int left = 0, right = 0;
  for (;;) {
    bool quiet = millis() - lastCommand > SIGNAL_TIMEOUT;
    left = nextPower(left, quiet ? 0 : toPower(wantLeft));
    right = nextPower(right, quiet ? 0 : toPower(wantRight));
    setMotor(LEFT_1, LEFT_2, left, FLIP_LEFT);
    setMotor(RIGHT_1, RIGHT_2, right, FLIP_RIGHT);
    vTaskDelay(pdMS_TO_TICKS(10));
  }
}

void setEyes(bool on) {
  eyesOn = on;
  digitalWrite(EYE_A, on ? HIGH : LOW);
  digitalWrite(EYE_B, on ? HIGH : LOW);
}

void sendStatus() {
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", eyesOn ? "{\"eyes\":true}" : "{\"eyes\":false}");
}

void handleDrive() {
  if (!server.hasArg("l") || !server.hasArg("r")) {
    server.send(400, "text/plain", "needs l and r");
    return;
  }
  wantLeft = server.arg("l").toInt();
  wantRight = server.arg("r").toInt();
  lastCommand = millis();
  sendStatus();
}

void setup() {
  // Motors off before anything else.
  const int motorPins[] = {RIGHT_1, RIGHT_2, LEFT_1, LEFT_2};
  for (int pin : motorPins) {
    pinMode(pin, OUTPUT);
    digitalWrite(pin, LOW);
  }
  pinMode(EYE_A, OUTPUT);
  pinMode(EYE_B, OUTPUT);
  setEyes(true);

  Serial.begin(115200);
  WiFi.mode(WIFI_AP);
  bool ok = WiFi.softAP(WIFI_NAME, WIFI_PASSWORD);
  Serial.println(ok ? "Wi-Fi ready: http://192.168.4.1" : "Wi-Fi failed. Is the password 8+ characters?");

  server.on("/", []() { server.send_P(200, "text/html", PAGE); });
  server.on("/drive", handleDrive);
  server.on("/eyes", []() {
    setEyes(server.arg("on") == "1");
    sendStatus();
  });
  server.on("/status", sendStatus);
  server.onNotFound([]() { server.send(404, "text/plain", "not found"); });
  server.begin();

  xTaskCreate(motorTask, "motors", 4096, nullptr, 2, nullptr);
}

void loop() {
  server.handleClient();
  delay(2);
}
