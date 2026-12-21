import sqlite3
from datetime import datetime

DB_NAME = "sbar_uci.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    
    # 1. Tabla de Usuarios con Roles
    c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            identificacion TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            contrasena TEXT NOT NULL,
            cargo TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    """)
    
    # 2. Tabla de Pacientes
    c.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            cama TEXT NOT NULL,
            identificacion TEXT UNIQUE NOT NULL,
            nombre_paciente TEXT NOT NULL,
            num_atencion TEXT NOT NULL,
            edad INTEGER NOT NULL,
            diagnostico TEXT,
            alergia_si_no TEXT,
            alergia_detalle TEXT,
            aislamiento TEXT,
            cant_periferico INTEGER DEFAULT 0,
            cant_picc INTEGER DEFAULT 0,
            cant_linea_media INTEGER DEFAULT 0,
            cant_cvc INTEGER DEFAULT 0,
            cant_linea_arterial INTEGER DEFAULT 0,
            cant_alto_flujo INTEGER DEFAULT 0,
            medico_tratante TEXT
        )
    """)
    
    # 3. Tabla de Entregas de Turno (Auditoría y Seguimiento)
    c.execute("""
        CREATE TABLE IF NOT EXISTS entregas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            hora TEXT,
            turno TEXT,
            cedula TEXT,
            paciente TEXT,
            cama TEXT,
            aislamiento TEXT,
            alerta_news TEXT,
            signos TEXT,
            infusiones TEXT,
            dispositivos TEXT,
            escalas_riesgo TEXT,
            recomendaciones TEXT,
            entrega_id TEXT,
            entrega_nombre TEXT,
            recibe TEXT
        )
    """)
    
    # Insertar usuarios de prueba si no existen
    usuarios_demo = [
        ("1015425905", "Enf. Leonardo Gutiérrez", "123456", "Enfermería UCI", "ASISTENCIAL"),
        ("999999", "Coord. Jefatura UCI", "admin123", "Coordinador(a) de Enfermería", "COORDINADOR")
    ]
    c.executemany("INSERT OR IGNORE INTO usuarios VALUES (?, ?, ?, ?, ?)", usuarios_demo)
    
    # Insertar pacientes ficticios para la demo si la tabla está vacía
    c.execute("SELECT COUNT(*) FROM pacientes")
    if c.fetchone()[0] == 0:
        pacientes_demo = [
            ("UCI-101", "10234567", "Carlos Mario Restrepo (Ficticio)", "AT-9981", 62,
             "J960 - Insuficiencia respiratoria aguda, Sepsis de origen urinario",
             "Si", "Penicilina / Ampicilina", "Contacto", 1, 0, 0, 1, 1, 0, "Dr. Alejandro Gómez"),
            ("UCI-102", "79456123", "María Elena Córdoba (Ficticio)", "AT-9982", 54,
             "I210 - Infarto agudo de miocardio anterior, Shock cardiogénico",
             "No", "", "Gotas", 2, 0, 0, 1, 1, 0, "Dra. Sofía Martínez"),
            ("UCI-103", "52890341", "Jorge Enrique Vargas (Ficticio)", "AT-9983", 71,
             "J189 - Neumonía multilobar grave, Ventilación mecánica invasiva",
             "Si", "Dipirona", "Respiratorio", 1, 1, 0, 0, 1, 0, "Dr. Alejandro Gómez")
        ]
        c.executemany("""
            INSERT INTO pacientes (
                cama, identificacion, nombre_paciente, num_atencion, edad, diagnostico,
                alergia_si_no, alergia_detalle, aislamiento, cant_periferico, cant_picc,
                cant_linea_media, cant_cvc, cant_linea_arterial, cant_alto_flujo, medico_tratante
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, pacientes_demo)
        
    conn.commit()
    conn.close()

# Inicializar tablas automáticamente al importar el módulo
init_db()

def registrar_usuario(identificacion, contrasena, nombre="Personal UCI", cargo="Enfermería", rol="ASISTENCIAL"):
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute(
            "INSERT INTO usuarios (identificacion, nombre, contrasena, cargo, rol) VALUES (?, ?, ?, ?, ?)",
            (identificacion, nombre, contrasena, cargo, rol)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def validar_login(identificacion, contrasena):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT identificacion, nombre, cargo, rol FROM usuarios WHERE identificacion = ? AND contrasena = ?",
        (identificacion, contrasena)
    )
    user = c.fetchone()
    conn.close()
    return dict(user) if user else None

def buscar_paciente(criterio):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM pacientes WHERE identificacion = ? OR num_atencion = ? OR cama = ?",
        (criterio, criterio.upper(), criterio.upper())
    )
    pac = c.fetchone()
    conn.close()
    return dict(pac) if pac else None

def guardar_entrega_sbar(datos):
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO entregas (
            fecha, hora, turno, cedula, paciente, cama, aislamiento, alerta_news,
            signos, infusiones, dispositivos, escalas_riesgo, recomendaciones,
            entrega_id, entrega_nombre, recibe
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datos["Fecha"], datos["Hora"], datos["Turno"], datos["Cédula"],
        datos["Paciente"], datos["Cama"], datos["Aislamiento"], datos["Alerta_NEWS"],
        datos["Signos"], datos["Infusiones Activas"], datos["Dispositivos"],
        datos["Escalas"], datos["Recomendaciones"], datos["Entrega_ID"],
        datos["Entrega"], datos["Recibe"]
    ))
    conn.commit()
    conn.close()
    return True

def obtener_historial_entregas():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM entregas ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]
    
def registrar_paciente(cama, identificacion, nombre, num_atencion, edad, diagnostico, alergia_si_no, alergia_detalle, aislamiento, medico):
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO pacientes (
                cama, identificacion, nombre_paciente, num_atencion, edad, diagnostico,
                alergia_si_no, alergia_detalle, aislamiento, medico_tratante
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            cama.upper(), identificacion, nombre, num_atencion.upper(),
            edad, diagnostico, alergia_si_no, alergia_detalle, aislamiento, medico
        ))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
