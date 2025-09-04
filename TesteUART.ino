#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// Endereço do LCD I2C (pode ser 0x27 ou 0x3F)
LiquidCrystal_I2C lcd(0x27, 16, 2);

void enviarComando(String cmd) {
  cmd.trim();
  Serial.println(cmd); // envia comando pelo UART0
  delay(500);

  String resposta = "";
  unsigned long start = millis();
  while (millis() - start < 1500) {
    while (Serial.available()) {
      char c = (char)Serial.read();
      resposta += c;
    }
  }

  lcd.clear();

  // Primeira linha (até 16 chars)
  lcd.setCursor(0, 0);
  if (resposta.length() > 16) {
    lcd.print(resposta.substring(0, 16));
  } else {
    lcd.print(resposta);
  }

  // Segunda linha (se tiver mais texto)
  if (resposta.length() > 16) {
    lcd.setCursor(0, 1);
    if (resposta.length() > 32) {
      lcd.print(resposta.substring(16, 32)); // corta em 32 chars
    } else {
      lcd.print(resposta.substring(16));
    }
  }

  delay(2000);
}

void setup() {
  Serial.begin(115200);
  lcd.init();
  lcd.backlight();

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Esperando...");
  delay(2000);
}

void loop() {
  enviarComando("ADICIONAR;1111;aaaa;10123;0");
  enviarComando("ADICIONAR;12345;joao;101010;1");
  enviarComando("LISTAR");
  enviarComando("BUSCAR;12345");
  enviarComando("MARCAR;12345;2025-09-02;22");
  enviarComando("MARCAR;1111;2025-09-02;21");
  enviarComando("ACESSO;12345");
  enviarComando("ACESSO;1111");
  enviarComando("CHECAR;2025-09-02");
  enviarComando("AUTORIZADO;12345");
  enviarComando("AUTORIZADO;1111");
  enviarComando("REMOVER;12345");
  enviarComando("REMOVER;1111");
  delay(10000);
}
