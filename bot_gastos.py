from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import sqlite3

app = Flask(__name__)

conn = sqlite3.connect("gastos.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS transacoes (tipo TEXT, valor REAL, descricao TEXT)")
conn.commit()

@app.route("/whatsapp", methods=["POST"])
def whatsapp_bot():
    msg = request.form.get("Body").lower()
    resp = MessagingResponse()
    reply = resp.message()

    if "gastei" in msg:
        try:
            partes = msg.split()
            valor = float(partes[1])
            descricao = " ".join(partes[2:])
            cursor.execute("INSERT INTO transacoes VALUES (?, ?, ?)", ("gasto", valor, descricao))
            conn.commit()
            reply.body(f"Gasto registrado: R${valor:.2f} ({descricao})")
        except:
            reply.body("Formato inválido! Exemplo: gastei 50 mercado")
    elif "recebi" in msg:
        try:
            partes = msg.split()
            valor = float(partes[1])
            descricao = " ".join(partes[2:])
            cursor.execute("INSERT INTO transacoes VALUES (?, ?, ?)", ("entrada", valor, descricao))
            conn.commit()
            reply.body(f"Entrada registrada: R${valor:.2f} ({descricao})")
        except:
            reply.body("Formato inválido! Exemplo: recebi 100 salário")
    elif "saldo" in msg:
        cursor.execute("SELECT SUM(valor) FROM transacoes WHERE tipo='entrada'")
        entradas = cursor.fetchone()[0] or 0
        cursor.execute("SELECT SUM(valor) FROM transacoes WHERE tipo='gasto'")
        gastos = cursor.fetchone()[0] or 0
        saldo = entradas - gastos
        reply.body(f"💰 Seu saldo atual é R${saldo:.2f}")
    elif "relatório" in msg:
        cursor.execute("SELECT * FROM transacoes")
        transacoes = cursor.fetchall()
        texto = "\n".join([f"{t[0]} - R${t[1]:.2f} ({t[2]})" for t in transacoes])
        reply.body("📊 Relatório de transações:\n" + texto)
    else:
        reply.body("Comandos:\n- gastei 50 mercado\n- recebi 100 salário\n- saldo\n- relatório")

    return str(resp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
