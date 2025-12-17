import sqlite3

DB_NAME = "bot_data.db"

def conectar():
    conn = sqlite3.connect(DB_NAME)
    return conn

def crear_tablas():
    conn = conectar()
    # Tabla para saber en qué paso de la conversación está el usuario
    conn.execute('''CREATE TABLE IF NOT EXISTS sesiones 
                    (telefono TEXT PRIMARY KEY, estado TEXT, temp_dato TEXT)''')
    # Tabla para guardar los recordatorios
    conn.execute('''CREATE TABLE IF NOT EXISTS recordatorios 
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, telefono TEXT, tarea TEXT, hora TEXT)''')
    conn.commit()
    conn.close()

def set_estado(telefono, estado, dato_temporal=''):
    conn = conectar()
    conn.execute("INSERT OR REPLACE INTO sesiones (telefono, estado, temp_dato) VALUES (?, ?, ?)", 
                 (telefono, estado, dato_temporal))
    conn.commit()
    conn.close()

def get_estado(telefono):
    conn = conectar()
    cursor = conn.execute("SELECT estado, temp_dato FROM sesiones WHERE telefono=?", (telefono,))
    fila = cursor.fetchone()
    conn.close()
    return fila if fila else (None, None)

def guardar_recordatorio(telefono, tarea, hora):
    conn = conectar()
    conn.execute("INSERT INTO recordatorios (telefono, tarea, hora) VALUES (?, ?, ?)", (telefono, tarea, hora))
    conn.commit()
    conn.close()

def listar_recordatorios(telefono):
    conn = conectar()
    cursor = conn.execute("SELECT id, tarea, hora FROM recordatorios WHERE telefono=?", (telefono,))
    items = cursor.fetchall()
    conn.close()
    return items

def eliminar_recordatorio(id_rec):
    conn = conectar()
    conn.execute("DELETE FROM recordatorios WHERE id=?", (id_rec,))
    conn.commit()
    conn.close()
