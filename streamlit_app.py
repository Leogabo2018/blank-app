import streamlit as st
import pandas as pd
from datetime import datetime
import time
import os
import database as db

st.set_page_config(
    page_title="SBAR Digital Pro", 
    page_icon="🏥", 
    layout="centered"
)

if "autenticado" not in st.session_state: st.session_state.autenticado = False
if "usuario_id" not in st.session_state: st.session_state.usuario_id = ""
if "usuario_nombre" not in st.session_state: st.session_state.usuario_nombre = ""
if "usuario_rol" not in st.session_state: st.session_state.usuario_rol = ""
if "turno" not in st.session_state: st.session_state.turno = ""
if "mostrar_registro" not in st.session_state: st.session_state.mostrar_registro = False

if "historial_entregas" not in st.session_state:
    st.session_state.historial_entregas = [
        {
            "Fecha": datetime.now().strftime("%Y-%m-%d"),
            "Hora": "07:00",
            "Turno": "Mañana (07:00 - 13:00)",
            "Cédula": "10234567",
            "Paciente": "Carlos Mario Restrepo (Ficticio)",
            "Cama": "UCI-101",
            "Aislamiento": "Contacto",
            "Signos": "TA: 118/74 | FC: 86 | FR: 18 | T°: 36.8 | SO2: 96%",
            "Infusiones Activas": "Noradrenalina: 0.08 mcg/kg/min | SSN 0.9%: 60 cc/h",
            "Recomendaciones": "Vigilar gasto urinario horario y control de gases arteriales.",
            "Entrega": "Enf. Turno Mañana",
            "Recibe": "Enf. Turno Tarde"
        }
    ]

def evaluar_signo(nombre, valor):
    if nombre == "FC":
        if 51 <= valor <= 90: return "🟢 Normal", "#d4edda", "#155724"
        elif 41 <= valor <= 50 or 91 <= valor <= 110: return "🟡 Alerta Moderada", "#fff3cd", "#856404"
        else: return "🔴 Alerta Crítica", "#f8d7da", "#721c24"
    elif nombre == "SO2":
        if valor >= 96: return "🟢 Normal", "#d4edda", "#155724"
        elif 94 <= valor <= 95: return "🟡 Alerta Moderada", "#fff3cd", "#856404"
        else: return "🔴 Alerta Crítica", "#f8d7da", "#721c24"
    return "🟢 Normal", "#d4edda", "#155724"

def render_badge(titulo, estado, bg, texto_color):
    st.markdown(f"""
        <div style="background-color:{bg}; padding:8px; border-radius:6px; border-left:4px solid {texto_color}; margin-bottom:5px;">
            <span style="color:{texto_color}; font-weight:bold;">{titulo}:</span> <span style="color:{texto_color};">{estado}</span>
        </div>
    """, unsafe_allow_html=True)

def obtener_estilo_aislamiento(tipo):
    estilos = {
        "Gotas": ("#d4edda", "#155724", "#28a745", "🟢"),
        "Protector": ("#fce4ec", "#880e4f", "#e91e63", "🌸"),
        "Respiratorio": ("#cce5ff", "#004085", "#007bff", "🔵"),
        "Contacto": ("#fff3cd", "#856404", "#ffc107", "🟡"),
        "Aerosol": ("#ffe5d0", "#8a3c00", "#fd7e14", "🟠")
    }
    return estilos.get(tipo, ("#f1f3f5", "#495057", "#adb5bd", "🛡️"))

if os.path.exists("logo_clinicas.png"):
    st.image("logo_clinicas.png", use_container_width=True)
else:
    col_l1, col_l2 = st.columns(2)
    with col_l1: st.markdown("<h4 style='text-align: center; color: #003366;'>🏥 Clínica del Country</h4>", unsafe_allow_html=True)
    with col_l2: st.markdown("<h4 style='text-align: center; color: #003366;'>🏥 Clínica La Colina</h4>", unsafe_allow_html=True)
st.markdown("<hr style='margin:10px 0px; border: 1px solid #e6e6e6;'/>", unsafe_allow_html=True)

if not st.session_state.autenticado:
    st.markdown("<h2 style='text-align: center; font-weight: bold; color: #111111;'>FORMATO DE RECIBO Y ENTREGA DE TURNO</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #555555; font-size: 15px;'>Gestión Clínica Asistencial Digital Sin Papel</p>", unsafe_allow_html=True)
    
    col_izq, col_centro, col_der = st.columns([1, 2, 1])
    
    with col_centro:
        if not st.session_state.mostrar_registro:
            st.markdown("<h4 style='text-align: center; color: #333333;'>🔐 Ingreso al Sistema</h4>", unsafe_allow_html=True)
            u_input = st.text_input("Identificación Institucional", placeholder="Ej: 123456")
            p_input = st.text_input("Contraseña", type="password", placeholder="******")
            t_sel = st.selectbox("Turno a Laborar", ["Mañana (07:00 - 13:00)", "Tarde (13:00 - 19:00)", "Noche (19:00 - 07:00)"])
            
        if st.button("INGRESAR A LA APLICACIÓN ➡️", use_container_width=True):
            if u_input.strip() and p_input.strip():
                        datos_usuario = db.validar_login(u_input.strip(), p_input.strip())
                        if datos_usuario:
                            st.session_state.autenticado = True
                            st.session_state.usuario_id = datos_usuario["identificacion"]
                            st.session_state.usuario_nombre = datos_usuario["nombre"]
                            st.session_state.usuario_rol = datos_usuario["rol"]
                            st.session_state.turno = t_sel
                            st.rerun()
                        else:
                            st.error("❌ Identificación o contraseña incorrectos.")
            else:
                st.error("⚠️ Ingresa usuario y contraseña.")
                    
        if st.button("¿No tienes usuario? Regístrate aquí 👤", use_container_width=True):
                st.session_state.mostrar_registro = True
                st.rerun()

        if st.session_state.mostrar_registro:
            st.markdown("<h4 style='text-align: center; color: #003366;'>📝 Registro de Nuevo Personal</h4>", unsafe_allow_html=True)
            nuevo_nombre = st.text_input("Nombre Completo y Título", placeholder="Ej: Enf. Ana María Pérez")
            nuevo_id = st.text_input("Número de Identificación (Será tu usuario)", placeholder="Digita tu cédula")
            nuevo_rol = st.selectbox("Perfil en el Servicio", ["ASISTENCIAL", "COORDINADOR"])
            nueva_pass = st.text_input("Crea tu contraseña (Mínimo 6 caracteres)", type="password", placeholder="******")

            if st.button("Confirmar y Guardar 💾", use_container_width=True):
                if len(nueva_pass) >= 6 and nuevo_id.strip() and nuevo_nombre.strip():
                    cargo_txt = "Coordinador(a) UCI" if nuevo_rol == "COORDINADOR" else "Enfermería UCI"
                    creado = db.registrar_usuario(nuevo_id.strip(), nueva_pass.strip(), nuevo_nombre.strip(), cargo_txt, nuevo_rol)
                    if creado:
                        st.success("¡Usuario registrado con éxito! Ya puedes iniciar sesión.")
                        time.sleep(1)
                        st.session_state.mostrar_registro = False
                        st.rerun()
                    else:
                        st.error("⚠️ Ese número de identificación ya está registrado.")
                else:
                    st.error("⚠️ Completa todos los campos y asegúrate de que la contraseña tenga mínimo 6 caracteres.")

            if st.button("⬅️ Volver al Inicio de Sesión", use_container_width=True):
                st.session_state.mostrar_registro = False
                st.rerun()
            
else:
    etiqueta_rol = "🛡️ COORDINACIÓN UCI" if st.session_state.usuario_rol == "COORDINADOR" else "🩺 ASISTENCIAL UCI"
    st.markdown(f"👤 **Sesión:** {st.session_state.usuario_nombre} (`{st.session_state.usuario_id}`) | **{etiqueta_rol}** | 🕒 **Turno:** {st.session_state.turno}")
    if st.button("❌ Cerrar Sesión (Salir)"):
        st.session_state.autenticado = False
        st.session_state.usuario_id = ""
        st.session_state.usuario_nombre = ""
        st.session_state.usuario_rol = ""
        st.rerun()
        
    st.markdown("### 🔍 Búsqueda del Paciente")
    criterio = st.text_input("Digita la Identificación o N° de Atención del Paciente:", value="10234567", placeholder="Ej: 10234567").strip()
    
    with st.expander("➕ Registrar Nuevo Ingreso en UCI (Modo Demo / Contingencia)"):
        col_np1, col_np2, col_np3 = st.columns(3)
        with col_np1:
            np_cama = st.text_input("Cama Asignada *", placeholder="Ej: UCI-104")
            np_id = st.text_input("Identificación / Cédula *", placeholder="Ej: 80123456")
        with col_np2:
            np_nombre = st.text_input("Nombre Completo del Paciente *", placeholder="Ej: Pedro Gómez (Ficticio)")
            np_atencion = st.text_input("N° de Atención *", placeholder="Ej: AT-9984")
        with col_np3:
            np_edad = st.number_input("Edad *", min_value=1, max_value=120, value=55)
            np_aisla = st.selectbox("Aislamiento Inicial", ["Ninguno", "Gotas", "Protector", "Respiratorio", "Contacto", "Aerosol"])

        col_np4, col_np5 = st.columns(2)
        with col_np4:
            np_alergia = st.radio("¿Alergias conocidas?", ["No", "Si"], horizontal=True)
            np_alergia_det = st.text_input("Detalle de Alergia (si aplica)", placeholder="Ej: AINES")
        with col_np5:
            np_medico = st.text_input("Médico Tratante", value="Dr. Alejandro Gómez")
            np_diag = st.text_input("Diagnóstico de Ingreso *", placeholder="Ej: Postoperatorio revascularización miocárdica")

        if st.button("💾 Guardar Nuevo Ingreso", use_container_width=True):
            if np_cama.strip() and np_id.strip() and np_nombre.strip() and np_atencion.strip() and np_diag.strip():
                guardado = db.registrar_paciente(
                    np_cama.strip(), np_id.strip(), np_nombre.strip(), np_atencion.strip(),
                    np_edad, np_diag.strip(), np_alergia, np_alergia_det.strip(), np_aisla, np_medico.strip()
                )
                if guardado:
                    st.success(f"✅ Paciente {np_nombre} registrado en {np_cama.upper()}. Búscalo arriba por su cédula o cama.")
                else:
                    st.error("⚠️ Ya existe un paciente con esa identificación.")
            else:
                st.error("⚠️ Completa todos los campos obligatorios (*).")

    paciente = db.buscar_paciente(criterio) if criterio else None
    
    if paciente:
        alergia_actual = st.session_state.get("alergia_radio", paciente.get('alergia_si_no', 'No'))
        detalle_alergia_actual = st.session_state.get("alergia_input", paciente.get('alergia_detalle', ''))
        aislamiento_actual = st.session_state.get("aislamiento_select", paciente.get('aislamiento', 'Ninguno'))

        st.markdown(f"""
            <div style="background-color: #e8f4fd; padding: 12px; border-radius: 8px; border-left: 6px solid #0066cc; margin-bottom: 10px;">
                <h4 style="margin: 0; color: #003366;">📌 Paciente: <b>{paciente['nombre_paciente']}</b></h4>
                <p style="margin: 4px 0 0 0; color: #333333; font-size: 14px;"><b>Ubicación:</b> {paciente['cama']} | <b>Atención:</b> {paciente['num_atencion']} | <b>Edad:</b> {paciente['edad']} años</p>
            </div>
        """, unsafe_allow_html=True)

        col_ban1, col_ban2 = st.columns(2)
        
        with col_ban1:
            if alergia_actual == "Sí":
                texto_alergia = detalle_alergia_actual if detalle_alergia_actual.strip() else "Especificar en Antecedentes"
                st.markdown(f"""
                    <div style="background-color: #f8d7da; color: #721c24; padding: 10px; border-radius: 8px; border-left: 6px solid #dc3545; margin-bottom: 12px;">
                        <span style="font-size: 14px; font-weight: bold;">🚨 ALERGIA ACTIVA</span><br>
                        <span style="font-size: 13px;">{texto_alergia}</span>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                    <div style="background-color: #f1f3f5; color: #495057; padding: 10px; border-radius: 8px; border-left: 6px solid #adb5bd; margin-bottom: 12px;">
                        <span style="font-size: 14px; font-weight: bold;">✅ SIN ALERGIAS</span><br>
                        <span style="font-size: 13px;">No reportadas en ingreso</span>
                    </div>
                """, unsafe_allow_html=True)
        with col_ban2:
            bg_aisla, txt_aisla, borde_aisla, icono_aisla = obtener_estilo_aislamiento(aislamiento_actual)
            if aislamiento_actual and aislamiento_actual != "Ninguno":
                st.markdown(f'<div style="background-color: {bg_aisla}; color: {txt_aisla}; padding: 10px; border-radius: 8px; border-left: 6px solid {borde_aisla}; margin-bottom: 12px;"><span style="font-size: 14px; font-weight: bold;">{icono_aisla} AISLAMIENTO {aislamiento_actual.upper()}</span><br><span style="font-size: 13px;">Aplicar protocolo de bioseguridad</span></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background-color: {bg_aisla}; color: {txt_aisla}; padding: 10px; border-radius: 8px; border-left: 6px solid {borde_aisla}; margin-bottom: 12px;"><span style="font-size: 14px; font-weight: bold;">{icono_aisla} SIN AISLAMIENTO</span><br><span style="font-size: 13px;">Precauciones estándar</span></div>', unsafe_allow_html=True)

    nombres_tabs = [
        "📋 S - SITUACIÓN",
        "🧬 B - ANTECEDENTES",
        "💧 LÍQUIDOS UCI",
        "🩺 A - EVALUACIÓN",
        "📌 R - RECOMENDACIONES",
        "🗂️ HISTORIAL"
    ]
    if st.session_state.usuario_rol == "COORDINADOR":
        nombres_tabs.append("🛡️ COORDINACIÓN UCI")

    tabs = st.tabs(nombres_tabs)
    tab_s, tab_b, tab_liq, tab_a, tab_r, tab_hist = tabs[:6]

    if paciente:
        with tab_s:
            st.markdown("#### 📌 Datos de la Situación")
            st.text_input("Cama Asignada", value=paciente['cama'], disabled=True)
            st.text_input("Número de Atención", value=paciente['num_atencion'], disabled=True)
            st.text_input("Edad del Paciente", value=f"{paciente['edad']} Años", disabled=True)
            diagnostico_input = st.text_area("💬 Diagnóstico Médico (Comentarios de la Entrega de Turno)", value=paciente['diagnostico'])

        with tab_b:
            st.markdown("#### 🧬 Historial y Dispositivos Clínicos")
            alergia_sel = st.radio(
                "¿Registra Alergias?", 
                ["No", "Sí"], 
                index=1 if paciente['alergia_si_no'] == "Sí" else 0, 
                horizontal=True,
                key="alergia_radio"
            )
            alergia_det = st.text_input(
                "Especificar Alergia:", 
                value=paciente['alergia_detalle'],
                key="alergia_input"
            ) if alergia_sel == "Sí" else ""
            
            opciones_aislamiento = ["Ninguno", "Gotas", "Protector", "Respiratorio", "Contacto", "Aerosol"]
            aisla_index = opciones_aislamiento.index(paciente['aislamiento']) if paciente['aislamiento'] in opciones_aislamiento else 0
            aislamiento_sel = st.selectbox(
                "Seleccione Tipo de Aislamiento:", 
                opciones_aislamiento, 
                index=aisla_index,
                key="aislamiento_select"
            )
            
            st.markdown("##### 🩹 Conteo Físico y Ubicación de Accesos Vasculares")
            c1, c2 = st.columns(2)
            with c1:
                c_peri = st.number_input("Acceso Periférico (Cantidad)", min_value=0, value=paciente['cant_periferico'])
                c_picc = st.number_input("Catéter Periférico PICC", min_value=0, value=paciente['cant_picc'])
                c_media = st.number_input("Catéter Línea Media", min_value=0, value=paciente['cant_linea_media'])
            with c2:
                c_cvc = st.number_input("Catéter Venoso Central (CVC)", min_value=0, value=paciente['cant_cvc'])
                c_art = st.number_input("Catéter Línea Arterial", min_value=0, value=paciente['cant_linea_arterial'])
                c_alto = st.number_input("Catéter Alto Flujo", min_value=0, value=paciente['cant_alto_flujo'])
                
            ubicacion_accesos = st.text_area("📍 Ubicación Anatómica, Calibre y Estado (Permeabilidad / Curación):", placeholder="Ej: CVC Yugular Der. 3 lúmenes permeable, curación limpia | AVP #20 MSI sin flebitis")
            medico_input = st.text_input("👨‍⚕️ Médico Tratante Asignado", value=paciente['medico_tratante'])

        with tab_liq:
            st.markdown("#### 💧 Goteo de Líquidos e Infusiones UCI")
            st.caption("Digita la velocidad de infusión (cc/h, mcg/kg/min, UI/h) únicamente en los medicamentos activos.")
            
            medicamentos_uci = [
                "Solución Salina Normal 0.9%",
                "Lactato de Ringer",
                "Dextrosa al 10%",
                "Potasio en adecuación (0.66 mEq/hr)",
                "Dexmedetomidina",
                "Noradrenalina",
                "Vasopresina",
                "Amiodarona",
                "Insulina Cristalina",
                "Nutrición Parenteral",
                "Fentanilo",
                "Midazolam",
                "Propofol"
            ]
            
            infusiones_registradas = {}
            col_m1, col_m2 = st.columns(2)
            for idx, med in enumerate(medicamentos_uci):
                contenedor = col_m1 if idx % 2 == 0 else col_m2
                with contenedor:
                    valor_goteo = st.text_input(f"💉 {med}", placeholder="Goteo / Dosis...", key=f"med_{idx}")
                    if valor_goteo.strip():
                        infusiones_registradas[med] = valor_goteo.strip()

        with tab_a:
            st.markdown("#### 🩺 Evaluación y Monitoreo")
            col_in1, col_in2 = st.columns(2)
            with col_in1:
                ta_s = st.number_input("Tensión Arterial Sistólica (mmHg)", value=120)
                ta_d = st.number_input("Tensión Arterial Diastólica (mmHg)", value=80)
                fc = st.number_input("Frecuencia Cardíaca (FC)", value=80)
            with col_in2:
                fr = st.number_input("Frecuencia Respiratoria (FR)", value=16)
                temp = st.number_input("Temperatura Corporal (°C)", value=36.5, format="%.1f")
                so2 = st.number_input("Saturación de Oxígeno (SO2 %)", value=98)
                
            dolor_sel = st.slider("Escala del Dolor", 0, 10, value=0)
            
            st.markdown("##### 🚨 Semáforo de Alertas Clínicas (NEWS2)")
            est_fc, bg_fc, tx_fc = evaluar_signo("FC", fc)
            est_so2, bg_so2, tx_so2 = evaluar_signo("SO2", so2)
            render_badge("Frecuencia Cardíaca", est_fc, bg_fc, tx_fc)
            render_badge("Saturación de Oxígeno", est_so2, bg_so2, tx_so2)

            st.markdown("##### 🫁 Soporte Oxigenoterapia")
            oxigeno_sel = st.radio("¿Tiene soporte de Oxígeno?", ["No", "Sí"], horizontal=True)
            oxigeno_det = st.text_input("Dispositivo y Flujo:") if oxigeno_sel == "Sí" else ""

            st.markdown("##### ⚠️ Escalas Clínicas de Riesgo")
            braden_sel = st.selectbox("Escala de Riesgo de Piel (Braden)", ["Riesgo Bajo", "Riesgo Medio", "Riesgo Alto"])
            morse_sel = st.selectbox("Escala de Riesgo de Caídas (Morse)", ["Riesgo Bajo", "Riesgo Medio", "Riesgo Alto"])
            
            heridas_input = st.text_area("🩹 Heridas, Drenes, Piel u Otros:")
            via_oral_input = st.text_area("🍽️ Estado de la Vía Oral:")
            
            st.markdown("##### 💧 Eliminación")
            tipo_orina = st.radio("Eliminación Urinaria:", ["Espontáneo", "Sonda Vesical"], horizontal=True)
            gasto_urinario = st.text_input("Gasto Urinario:", placeholder="Ej: 450 cc en el turno / 0.8 cc/kg/h")
            deposicion_sel = st.radio("Deposición:", ["Sí", "No"], horizontal=True)

        with tab_r:
            st.markdown("#### 📋 Recomendaciones de Entrega de Turno")
            recomendaciones_turno = st.text_area("💬 Recomendaciones y Novedades del Turno:", placeholder="Escribe aquí las recomendaciones que se comentan durante la entrega de turno...", height=120)
            plan_input = st.text_area("📝 Plan de Cuidados de Enfermería y Pendientes:", placeholder="Laboratorios, imágenes diagnósticas, valoraciones o procedimientos pendientes...")
            alerta_input = st.text_input("🚨 Escala de Alerta Temprana (Observaciones NEWS2):", placeholder="Puntaje u observaciones de seguimiento...")
            recibe_input = st.text_input("👤 Identificación del Auxiliar o Jefe que Recibe:")
            
            if st.button("💾 FINALIZAR Y GUARDAR ENTREGA DE TURNO", use_container_width=True):
                resumen_infusiones = " | ".join([f"{k}: {v}" for k, v in infusiones_registradas.items()]) if infusiones_registradas else "Sin infusiones activas"
                resumen_signos = f"TA: {ta_s}/{ta_d} | FC: {fc} | FR: {fr} | T°: {temp} | SO2: {so2}%"
    
                if "Crítica" in est_fc or "Crítica" in est_so2:
                    estado_alerta_general = "🔴 Crítica"
                elif "Moderada" in est_fc or "Moderada" in est_so2:
                    estado_alerta_general = "🟡 Moderada"
                else:
                    estado_alerta_general = "🟢 Normal"
    
                lista_disp = []
                if c_cvc > 0: lista_disp.append(f"CVC({c_cvc})")
                if c_art > 0: lista_disp.append(f"L.Art({c_art})")
                if c_picc > 0: lista_disp.append(f"PICC({c_picc})")
                if c_peri > 0: lista_disp.append(f"Perif({c_peri})")
                resumen_disp = ", ".join(lista_disp) if lista_disp else "Sin accesos invasivos"
    
                nuevo_registro = {
                    "Fecha": datetime.now().strftime("%Y-%m-%d"),
                    "Hora": datetime.now().strftime("%H:%M"),
                    "Turno": st.session_state.turno,
                    "Cédula": paciente['identificacion'],
                    "Paciente": paciente['nombre_paciente'],
                    "Cama": paciente['cama'],
                    "Aislamiento": aislamiento_sel,
                    "Alerta_NEWS": estado_alerta_general,
                    "Signos": resumen_signos,
                    "Infusiones Activas": resumen_infusiones,
                    "Dispositivos": resumen_disp,
                    "Escalas": f"Braden: {braden_sel} | Morse: {morse_sel}",
                    "Recomendaciones": recomendaciones_turno if recomendaciones_turno.strip() else "Sin novedades registradas",
                    "Entrega_ID": st.session_state.usuario_id,
                    "Entrega": st.session_state.usuario_nombre,
                    "Recibe": recibe_input if recibe_input.strip() else "Pendiente firma"
                }
    
                db.guardar_entrega_sbar(nuevo_registro)
                st.success("¡Entrega de turno guardada con éxito! Ya puedes consultarla en la pestaña '🗂️ HISTORIAL'.")
            else:
                with tab_s:
                    st.warning("⚠️ Digita una cédula válida arriba (ej: 10234567, 79456123 o UCI-101) para cargar los datos del paciente.")

            with tab_hist:
                st.markdown("#### 🗂️ Historial y Consulta de Entregas de Turno")
            registros_db = db.obtener_historial_entregas()
    
        if registros_db:
            df_historial = pd.DataFrame(registros_db)
            df_historial.columns = [c.lower() for c in df_historial.columns]

            columnas_requeridas = [
                "fecha", "hora", "turno", "cama", "cedula", "paciente",
                "aislamiento", "alerta_news", "signos", "infusiones",
                "recomendaciones", "entrega", "recibe"
            ]
            for col in columnas_requeridas:
                if col not in df_historial.columns:
                    df_historial[col] = "N/A"

            df_vista = df_historial[columnas_requeridas].rename(columns={
                "fecha": "Fecha", "hora": "Hora", "turno": "Turno", "cama": "Cama",
                "cedula": "Cédula", "paciente": "Paciente", "aislamiento": "Aislamiento",
                "alerta_news": "Estado NEWS2", "signos": "Signos", "infusiones": "Infusiones Activas",
                "recomendaciones": "Recomendaciones", "entrega": "Entrega", "recibe": "Recibe"
            })

        
            col_f1, col_f2, col_f3 = st.columns(3)
            with col_f1:
                    filtro_cedula = st.text_input("Filtrar por Cédula o Cama:", placeholder="Ej: 10234567 o UCI-101").strip()
            with col_f2:
                    filtro_fecha = st.text_input("Filtrar por Fecha (AAAA-MM-DD):", placeholder="Ej: 2026-12-19").strip()
            with col_f3:
                    opciones_turno = ["Todos", "Mañana (07:00 - 13:00)", "Tarde (13:00 - 19:00)", "Noche (19:00 - 07:00)"]
                    filtro_turno = st.selectbox("Filtrar por Turno:", opciones_turno)
    
            if filtro_cedula:
                    df_vista = df_vista[
                        df_vista["Cédula"].str.contains(filtro_cedula, case=False, na=False) |
                        df_vista["Cama"].str.contains(filtro_cedula, case=False, na=False)
                    ]
            if filtro_fecha:
                    df_vista = df_vista[df_vista["Fecha"].str.contains(filtro_fecha, case=False, na=False)]
            if filtro_turno != "Todos":
                    df_vista = df_vista[df_vista["Turno"] == filtro_turno]
    
            st.markdown(f"**Registros encontrados:** {len(df_vista)}")
    
            if not df_vista.empty:
                    st.dataframe(df_vista, use_container_width=True, hide_index=True)
                    csv_data = df_vista.to_csv(index=False).encode('utf-8-sig')
                    st.download_button(
                        label="📥 Descargar Reporte de Turnos (Excel / CSV)",
                        data=csv_data,
                        file_name=f"historial_entregas_sbar_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            else:
                    st.info("No se encontraron entregas de turno con los filtros seleccionados.")
        else:
                st.info("Aún no hay entregas de turno registradas en la base de datos.")
    
        if st.session_state.usuario_rol == "COORDINADOR":
            with tabs[6]:
                st.markdown("### 🛡️ Panel Gerencial y Auditoría de Coordinación UCI")
                st.caption("Vista exclusiva para Jefatura de Enfermería: seguimiento clínico en tiempo real y trazabilidad de relevos.")
    
                registros_coord = db.obtener_historial_entregas()
    
                if registros_coord:
                    df_c = pd.DataFrame(registros_coord)
    
                    k1, k2, k3, k4 = st.columns(4)
                    with k1:
                        st.metric("Total Entregas", len(df_c))
                    with k2:
                        criticos = len(df_c[df_c["alerta_news"].str.contains("Crítica", na=False)])
                        st.metric("Alertas Críticas NEWS2", criticos)
                    with k3:
                        aislados = len(df_c[df_c["aislamiento"] != "Ninguno"])
                        st.metric("Con Aislamiento", aislados)
                    with k4:
                        sin_firma = len(df_c[df_c["recibe"] == "Pendiente firma"])
                        st.metric("Pendientes Firma", sin_firma)
    
                    st.markdown("#### 👩‍⚕️ Auditoría de Cumplimiento del Personal")
                    filtro_prof = st.text_input("Buscar por profesional que entrega:", placeholder="Ej: Leonardo").strip()
    
                df_c.columns = [c.lower() for c in df_c.columns]
                cols_coord = [
                    "fecha", "hora", "turno", "cama", "paciente", "alerta_news",
                    "aislamiento", "dispositivos", "escalas_riesgo", "entrega", "recibe"
                ]
                for col in cols_coord:
                    if col not in df_c.columns:
                        df_c[col] = "N/A"

                df_auditoria = df_c[cols_coord].rename(columns={
                    "fecha": "Fecha", "hora": "Hora Exacta", "turno": "Turno",
                    "cama": "Cama", "paciente": "Paciente", "alerta_news": "Alerta NEWS2",
                    "aislamiento": "Aislamiento", "dispositivos": "Dispositivos",
                    "escalas_riesgo": "Riesgo Piel/Caídas", "entrega": "Entregó Turno", "recibe": "Recibió Turno"
                })
    
                    if filtro_prof:
                        df_auditoria = df_auditoria[df_auditoria["Entregó Turno"].str.contains(filtro_prof, case=False, na=False)]
    
                    st.dataframe(df_auditoria, use_container_width=True, hide_index=True)
    
                    csv_coord = df_auditoria.to_csv(index=False).encode('utf-8-sig')
                    st.download_button(
                        label="📊 Exportar Auditoría de Coordinación (Excel / CSV)",
                        data=csv_coord,
                        file_name=f"auditoria_coordinacion_uci_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.info("Realiza una entrega de prueba con el perfil Asistencial para visualizar las métricas aquí.")
                
