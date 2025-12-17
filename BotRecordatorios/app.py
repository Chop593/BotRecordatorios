from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import database as db

app = Flask(__name__)

# Creamos la base de datos al iniciar
db.crear_tablas()

@app.route("/whatsapp", methods=['POST'])
def whatsapp_reply():
    msg_recibido = request.values.get('Body', '').strip()
    telefono = request.values.get('From')
    resp = MessagingResponse()
    
    # Obtenemos en qué paso está el usuario
    estado_actual, dato_temp = db.get_estado(telefono)
    msg_lower = msg_recibido.lower()

    # --- COMANDOS DE REINICIO ---
    if msg_lower in ['hola', 'menu', 'inicio', 'cancelar', 'salir']:
        db.set_estado(telefono, 'MENU')
        resp.message(
            "🤖 *Bot Recordatorios*\n"
            "1️⃣ Agregar tarea\n"
            "2️⃣ Ver lista\n"
            "3️⃣ Borrar tarea\n\n"
            "_Escribe el número de la opción._"
        )
        return str(resp)

    # --- FLUJO PRINCIPAL ---
    if estado_actual == 'MENU':
        if msg_lower == '1':
            db.set_estado(telefono, 'ESPERANDO_TAREA')
            resp.message("📝 ¿Qué tarea quieres recordar?")
        elif msg_lower == '2':
            tareas = db.listar_recordatorios(telefono)
            if not tareas:
                resp.message("📭 No tienes tareas.")
            else:
                txt = "*📅 Tus Tareas:*\n"
                for t in tareas:
                    txt += f"- {t[1]} (Hora: {t[2]})\n"
                resp.message(txt)
        elif msg_lower == '3':
            tareas = db.listar_recordatorios(telefono)
            if not tareas:
                resp.message("📭 Nada que borrar.")
            else:
                txt = "*🗑️ Escribe el ID para borrar:*\n"
                for t in tareas:
                    txt += f"[{t[0]}] {t[1]}\n"
                db.set_estado(telefono, 'ESPERANDO_ID')
                resp.message(txt)
        else:
            resp.message("⚠️ Opción no válida. Escribe 1, 2 o 3.")

    elif estado_actual == 'ESPERANDO_TAREA':
        db.set_estado(telefono, 'ESPERANDO_HORA', dato_temporal=msg_recibido)
        resp.message(f"⏰ ¿A qué hora para '{msg_recibido}'?")

    elif estado_actual == 'ESPERANDO_HORA':
        db.guardar_recordatorio(telefono, dato_temp, msg_recibido)
        db.set_estado(telefono, 'MENU')
        resp.message("✅ ¡Guardado! Escribe *menu* para volver.")

    elif estado_actual == 'ESPERANDO_ID':
        try:
            db.eliminar_recordatorio(int(msg_recibido))
            db.set_estado(telefono, 'MENU')
            resp.message("🗑️ Eliminado. Escribe *menu* para volver.")
        except:
            resp.message("⚠️ Error. Escribe solo el número ID.")
            
    else:
        resp.message("👋 Hola! Escribe *menu*.")

    return str(resp)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
