import serial
import mysql.connector
from datetime import datetime
import time
import re

# Configuração da serial
ser = serial.Serial("/dev/ttyACM0", 115200, timeout=1)

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="esp32",
        password="senha_segura",
        database="porta"
    )

# Funções
def listar_usuarios():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()
    cursor.close()
    db.close()
    if usuarios:
        return str(usuarios)
    else:
        return "ERRO: Nenhum usuario encontrado"

def buscar_usuario(rfid):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE rfid=%s", (rfid,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    if user:
        return str(user)
    else:
        return "ERRO: Usuario nao encontrado"

def adicionar(rfid, nome, RA, autorizado):
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (rfid, nome, RA, autorizado) VALUES (%s,%s,%s,%s) "
            "ON DUPLICATE KEY UPDATE nome=VALUES(nome), RA=VALUES(RA), autorizado=VALUES(autorizado)",
            (rfid, nome, int(RA), int(autorizado))
        )
        db.commit()
        cursor.close()
        db.close()
        return "OK: Usuario adicionado"
    except Exception as e:
        cursor.close()
        db.close()
        return f"ERRO: {e}"

def remover(rfid):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM horarios WHERE rfid_usuario=%s", (rfid,))
    db.commit()
    cursor.execute("DELETE FROM usuarios WHERE rfid=%s", (rfid,))
    db.commit()
    cursor.close()
    db.close()
    return ";OK: Usuario removido"

def marcar_horario(rfid, dia, hora):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM horarios WHERE dia=%s AND rfid_usuario=%s", (dia, rfid))
    if cursor.fetchone():
        cursor.close()
        db.close()
        return "ERROVoce ja marcou horario nesse dia: vc ja marcou nesse dia"
    cursor.execute("SELECT * FROM horarios WHERE dia=%s AND HOUR(hora_inicio)=%s", (dia, hora))
    if cursor.fetchone():
        cursor.close()
        db.close()
        return "ERRO: alguem marcou nesse horario"
    horario_full = f"{dia} {hora}:00:00"
    cursor.execute("INSERT INTO horarios (rfid_usuario, dia, hora_inicio) VALUES (%s,%s,%s)", (rfid, dia, horario_full))
    db.commit()
    cursor.close()
    db.close()
    return "OK: Horario marcado"

def entrar(rfid):
    agora = datetime.now()
    dia = agora.strftime("%Y-%m-%d")
    hora = agora.strftime("%H")
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT rfid_usuario FROM horarios WHERE dia=%s AND HOUR(hora_inicio)=%s",(dia, hora))
    resultado = cursor.fetchone()
    cursor.execute("SELECT * FROM usuarios WHERE rfid=%s AND autorizado=1",(rfid,))
    autorizado = cursor.fetchone()

    if resultado and resultado["rfid_usuario"] != rfid and not autorizado:
        cursor.close()
        db.close()
        return "ERRO: Outro usuario marcou nesse horario"
    cursor.execute("SELECT nome FROM usuarios WHERE rfid=%s",(rfid,))
    nome = cursor.fetchone()
    if not nome:
        cursor.close()
        db.close()
        return "ERRO: Usuario nao cadastrado"
    cursor.execute("INSERT INTO historico (rfid_usuario,nome,hora_entrada) VALUES (%s,%s,%s)", (rfid, nome["nome"], agora))
    db.commit()
    cursor.close()
    db.close()
    return "OK: Abrir porta"

def checar_horario(dia):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT DATE_FORMAT(hora_inicio, '%H:%i') FROM horarios WHERE dia=%s", (dia,))
    horarios = cursor.fetchall()
    cursor.close()
    db.close()
    if horarios:
        string = str(horarios)
        numbers = re.findall(r'\d+', string)  # extract full numbers
        return ",".join(numbers)  # Remove os colchetes
    else:
        return "ERRO: Nenhum horario encontrado"

def autorizar(rfid):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE rfid=%s AND autorizado=1", (rfid,))
    if(cursor.fetchone() is None):
        cursor.close()
        db.close()
        return "ERRO: Usuario nao autorizado"
    cursor.close()
    db.close()
    return "OK: Usuario autorizado"
# Loop principal
while True:
    if ser.in_waiting:
        line = ser.readline().decode().strip()
        if not line:
            continue

        parts = [p.strip() for p in line.split(";")]
        comando = parts[0].upper()

        try:
            if comando == "ADICIONAR" and len(parts) == 5:
                resposta = adicionar(parts[1], parts[2], parts[3], parts[4])
            elif comando == "BUSCAR" and len(parts) == 2:
                resposta = buscar_usuario(parts[1])
            elif comando == "REMOVER" and len(parts) == 2:
                resposta = remover(parts[1])
            elif comando == "MARCAR" and len(parts) == 4:
                resposta = marcar_horario(parts[1], parts[2], parts[3])
            elif comando == "ACESSO" and len(parts) == 2:
                resposta = entrar(parts[1])
            elif comando == "LISTAR":
                resposta = listar_usuarios()
            elif comando == "CHECAR" and len(parts) == 2:
                resposta = checar_horario(parts[1])
            elif comando == "AUTORIZADO" and len(parts) == 2:
                resposta = autorizar(parts[1])
            else:
                resposta = "ERRO: Comando invalido"
        except Exception as e:
            resposta = f"ERRO: {e}"

        ser.write((resposta).encode())
    time.sleep(0.1)
