import serial
import pymysql
import time

# Configuração da porta serial
ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)

# Conexão MySQL
conn = pymysql.connect(
    host='localhost',
    user='esp32',
    password='senha_segura',
    database='portadb',
    charset='latin1'  # ajusta conforme o charset do banco
)
cursor = conn.cursor()

def process_command(cmd):
    try:
        parts = cmd.strip().split(';')
        action = parts[0].upper()
        table = parts[1]
        
        if action == "GET":
            # Condição ou default "1=1"
            cond = parts[2] if len(parts) > 2 else '1=1'
            cursor.execute(f"SELECT * FROM {table} WHERE {cond}")
            rows = cursor.fetchall()

            if not rows:
                return "RFID nao achado"  # resposta quando não há registros

            # Converte para string UTF-8
            result_str = ''
            for row in rows:
                # converte cada coluna para string
                row_str = ', '.join([str(col) for col in row])
                result_str += row_str + '; '
            return result_str

        elif action == "ADD":
            values = parts[2]  # Ex: "name='Rafael',age=22"
            cursor.execute(f"INSERT INTO {table} SET {values}")
            conn.commit()
            return "OK"

        elif action == "DELETE":
            cond = parts[2] if len(parts) > 2 else '1=0'
            cursor.execute(f"DELETE FROM {table} WHERE {cond}")
            conn.commit()
            return "OK"

        else:
            return "COMANDO DESCONHECIDO"

    except Exception as e:
        return f"ERRO: {e}"

# Loop principal
while True:
    if ser.in_waiting > 0:
        command = ser.readline().decode('latin1').strip()  # decodifica conforme charset do banco
        result = process_command(command)
        # envia para ESP32 como UTF-8
        ser.write((result + '\n').encode('utf-8'))
    time.sleep(0.1)

