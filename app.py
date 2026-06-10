from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "taxi.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS viajes")  # Esto borra cualquier rastro viejo que cause error
    cursor.execute("""
        CREATE TABLE viajes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            origen TEXT NOT NULL,
            destino TEXT NOT NULL,
            monto_bs REAL,
            estado TEXT DEFAULT 'PENDIENTE'
        )
    """)
    conn.commit()
    conn.close()

@app.route('/cliente')
def vista_cliente():
    return render_template('cliente.html')

@app.route('/conductor')
def vista_conductor():
    return render_template('conductor.html')

@app.route('/api/pedir_taxi', methods=['POST'])
def pedir_taxi():
    data = request.json
    origen = data.get('origen')
    destino = data.get('destino')
    monto_bs = 250.00  # Tarifa fija en Bolívares para evitar cálculos rotos
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO viajes (origen, destino, monto_bs) VALUES (?, ?, ?)", (origen, destino, monto_bs))
    conn.commit()
    conn.close()
    return jsonify({"status": "OK", "monto": monto_bs})

@app.route('/api/buscar_mision', methods=['GET'])
def buscar_mision():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, origen, destino, monto_bs FROM viajes WHERE estado = 'PENDIENTE' ORDER BY id DESC LIMIT 1")
    viaje = cursor.fetchone()
    conn.close()
    
    if viaje:
        return jsonify({
            "hay_viaje": True,
            "id": viaje[0],
            "origen": viaje[1],
            "destino": viaje[2],
            "monto": viaje[3]
        })
    return jsonify({"hay_viaje": False})

@app.route('/api/aceptar_mision', methods=['POST'])
def aceptar_mision():
    data = request.json
    viaje_id = data.get('id')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE viajes SET estado = 'ACEPTADO' WHERE id = ?", (viaje_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "OK"})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)