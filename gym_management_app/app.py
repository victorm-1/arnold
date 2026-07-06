import streamlit as st
import sqlite3
from datetime import date
from database import init_db, get_connection

st.set_page_config(page_title="Control de Cuentas - Arnold Gym", page_icon="🏋️", layout="wide")

st.markdown("""
<style>
    .stApp, [data-testid="stAppViewContainer"], .main .block-container {
        background-color: #0a0a0a !important;
    }
    [data-testid="stSidebar"] {
        background-color: #111111 !important;
    }
    [data-testid="stSidebar"] * {
        color: #cccccc !important;
    }
    h1, h2, h3, h4, h5, h6, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #39FF14 !important;
    }
    p, span, label, .stMarkdown p {
        color: #cccccc !important;
    }
    .stButton > button {
        background-color: #1a1a1a !important;
        color: #39FF14 !important;
        border: 1px solid #39FF14 !important;
        border-radius: 8px !important;
        font-weight: bold !important;
    }
    .stButton > button:hover {
        background-color: #39FF14 !important;
        color: #000000 !important;
    }
    .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #333333 !important;
        border-radius: 8px !important;
    }
    .stNumberInput > div > div > input {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #333333 !important;
        border-radius: 8px !important;
    }
    .stSelectbox > div > div {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }
    [data-testid="stForm"] {
        background-color: #111111 !important;
        border: 1px solid #39FF14 !important;
        border-radius: 12px !important;
        padding: 16px !important;
    }
    [data-testid="stForm"] button {
        background-color: #39FF14 !important;
        color: #000000 !important;
        border: none !important;
    }
    [data-testid="stForm"] button:hover {
        background-color: #2ecc0f !important;
    }
    [data-testid="stMetric"] {
        background-color: #111111 !important;
        border: 1px solid #222222 !important;
        border-radius: 12px !important;
        padding: 12px !important;
    }
    [data-testid="stMetricValue"] {
        color: #39FF14 !important;
    }
    [data-testid="stMetricLabel"] {
        color: #888888 !important;
    }
    .stSuccess {
        background-color: #0d2b0d !important;
        border: 1px solid #39FF14 !important;
        border-radius: 8px !important;
    }
    .stSuccess * {
        color: #39FF14 !important;
    }
    .stWarning {
        background-color: #2b2b0d !important;
        border: 1px solid #FFB800 !important;
        border-radius: 8px !important;
    }
    .stWarning * {
        color: #FFB800 !important;
    }
    .stError {
        background-color: #2b0d0d !important;
        border: 1px solid #FF4444 !important;
        border-radius: 8px !important;
    }
    .stError * {
        color: #FF4444 !important;
    }
    .stInfo {
        background-color: #0d1a2b !important;
        border: 1px solid #00A2FF !important;
        border-radius: 8px !important;
    }
    [data-testid="stSidebar"] [data-testid="stSidebar"] .stButton > button {
        background-color: #1a1a1a !important;
        color: #39FF14 !important;
        border: 1px solid #39FF14 !important;
    }
    [data-testid="stSidebar"] [data-testid="stSidebar"] .stButton > button:hover {
        background-color: #39FF14 !important;
        color: #000000 !important;
    }
    hr {
        border-color: #222222 !important;
    }
    [data-testid="stHorizontalBlock"] button {
        text-align: left !important;
        font-size: 14px !important;
    }
</style>
""", unsafe_allow_html=True)

init_db()

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "editing" not in st.session_state:
    st.session_state.editing = None
if "history" not in st.session_state:
    st.session_state.history = None


def get_payment_status(client_id):
    today = date.today()
    current_month = today.strftime("%Y-%m")
    day = today.day
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as c FROM payments WHERE client_id=? AND month=?", (client_id, current_month))
    paid = cursor.fetchone()["c"] > 0
    conn.close()
    if paid:
        return "PAGADO"
    if day <= 10:
        return "PENDIENTE"
    return "VENCIDO"


def get_all_clients():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clients ORDER BY name ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def main():
    st.title("🏋️ Control de Cuentas - Arnold Gym")
    st.caption("📅 Pago del 1 al 10 de cada mes · Vencido después del día 10")

    st.sidebar.title("🏋️ Arnold Gym")
    if st.sidebar.button("📊 Dashboard", use_container_width=True):
        st.session_state.page = "Dashboard"
        st.experimental_rerun()
    if st.sidebar.button("👥 Clientes", use_container_width=True):
        st.session_state.page = "Clientes"
        st.experimental_rerun()

    page = st.session_state.page

    if page == "Dashboard":
        show_dashboard()
    else:
        show_clients()


def show_dashboard():
    st.header("📊 Dashboard")
    today = date.today()
    clients = get_all_clients()

    total = len(clients)
    paid = 0
    pending = 0
    overdue = 0
    revenue = 0.0
    collected = 0.0

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(amount) as total FROM payments WHERE month=?", (today.strftime("%Y-%m"),))
    row = cursor.fetchone()
    collected = row["total"] or 0.0
    conn.close()

    for c in clients:
        status = get_payment_status(c["id"])
        if status == "PAGADO":
            paid += 1
        elif status == "PENDIENTE":
            pending += 1
        else:
            overdue += 1
        revenue += c["fee_value"] or 0

    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
    col1.metric("Total Clientes", total)
    col2.metric("✅ Pagados", paid)
    col3.metric("⏳ Pendientes", pending)
    col4.metric("❌ Vencidos", overdue)
    col5.metric("💰 Esperados", f"${revenue:g}")
    col6.metric("💵 Cobrados", f"${collected:g}")
    col7.metric("📋 Falta Cobrar", f"${revenue - collected:g}")


def show_clients():
    st.header("👥 Control de Clientes")

    st.subheader("➕ Nuevo Cliente")
    with st.form("add_client", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Nombre *")
            surname = st.text_input("Apellido *")
            phone = st.text_input("Teléfono")
            dni = st.text_input("DNI")
        with c2:
            address = st.text_input("Dirección")
            fee = st.number_input("Valor Cuota ($)", min_value=0.0, step=100.0)
        if st.form_submit_button("Guardar Cliente"):
            if name and surname:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO clients (name, surname, phone, dni, address, fee_value) VALUES (?, ?, ?, ?, ?, ?)",
                               (name, surname, phone, dni, address, float(fee)))
                conn.commit()
                conn.close()
                st.success(f"✅ {name} {surname} agregado correctamente")
                st.experimental_rerun()
            else:
                st.warning("⚠️ Nombre y apellido son obligatorios")

    clients = get_all_clients()

    st.subheader(f"📋 Lista de Clientes ({len(clients)})")
    search = st.text_input("🔍 Buscar por nombre, apellido o DNI", placeholder="Escriba para filtrar...")

    if search:
        s = search.lower()
        clients = [c for c in clients if s in (c["name"] or "").lower() or s in (c["surname"] or "").lower() or s in (c["dni"] or "").lower()]

    for client in clients:
        status = get_payment_status(client["id"])

        if st.session_state.get("history") == client["id"]:
            st.subheader(f"{client['name']} {client['surname']}")
            st.caption(f"DNI: {client['dni'] or '-'} — Tel: {client['phone'] or '-'} — Dir: {client['address'] or '-'} — ${client['fee_value'] or 0:g}/mes — {status}")

            btn1, btn2, btn3 = st.columns(3)
            with btn1:
                if status != "PAGADO":
                    if st.button("💳 Cobrar", key=f"cobrar_{client['id']}", use_container_width=True):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("SELECT COUNT(*) as c FROM payments WHERE client_id=? AND month=?",
                                       (client["id"], date.today().strftime("%Y-%m")))
                        exists = cursor.fetchone()["c"] > 0
                        if not exists:
                            cursor.execute("INSERT INTO payments (client_id, amount, month) VALUES (?, ?, ?)",
                                           (client["id"], client["fee_value"] or 0, date.today().strftime("%Y-%m")))
                            conn.commit()
                            conn.close()
                            st.experimental_rerun()
                        else:
                            st.warning("Ya cobró este mes")
                            conn.close()
            with btn2:
                if st.button("✏️ Editar", key=f"edit_h_{client['id']}", use_container_width=True):
                    st.session_state.editing = client["id"]
                    st.session_state.history = None
                    st.experimental_rerun()
            with btn3:
                if st.button("🗑️ Eliminar", key=f"del_h_{client['id']}", use_container_width=True):
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM payments WHERE client_id=?", (client["id"],))
                    cursor.execute("DELETE FROM clients WHERE id=?", (client["id"],))
                    conn.commit()
                    conn.close()
                    st.session_state.history = None
                    st.experimental_rerun()

            st.markdown("---")
            st.subheader("📄 Historial de Pagos")
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM payments WHERE client_id=? ORDER BY month DESC", (client["id"],))
            payments = cursor.fetchall()
            conn.close()
            if payments:
                total_paid = sum(p["amount"] for p in payments)
                st.info(f"Total pagado: **${total_paid:g}** en **{len(payments)}** meses")
                for p in payments:
                    st.success(f"✅ **{p['month']}** — ${p['amount']:g} — {p['paid_at']}")
            else:
                st.warning("No tiene pagos registrados")

            if st.button("⬅️ Volver a la lista"):
                st.session_state.history = None
                st.experimental_rerun()
        elif st.session_state.get("editing") == client["id"]:
            st.subheader(f"✏️ Editando: {client['name']} {client['surname']}")
            with st.form(f"edit_{client['id']}"):
                ec1, ec2 = st.columns(2)
                with ec1:
                    ename = st.text_input("Nombre", value=client["name"])
                    esurname = st.text_input("Apellido", value=client["surname"])
                    ephone = st.text_input("Teléfono", value=client["phone"] or "")
                    edni = st.text_input("DNI", value=client["dni"] or "")
                with ec2:
                    eaddress = st.text_input("Dirección", value=client["address"] or "")
                    efee = st.number_input("Valor Cuota ($)", min_value=0.0, step=100.0, value=float(client["fee_value"] or 0))
                fc1, fc2 = st.columns(2)
                with fc1:
                    if st.form_submit_button("💾 Guardar"):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE clients SET name=?, surname=?, phone=?, dni=?, address=?, fee_value=? WHERE id=?",
                                       (ename, esurname, ephone, edni, eaddress, float(efee), client["id"]))
                        conn.commit()
                        conn.close()
                        st.session_state.editing = None
                        st.experimental_rerun()
                with fc2:
                    if st.form_submit_button("❌ Cancelar"):
                        st.session_state.editing = None
                        st.experimental_rerun()
        else:
            pay_btn = ""
            if status != "PAGADO":
                pay_btn = f" [💳 Pagar](#)"
            status_icon = "✅" if status == "PAGADO" else ("⏳" if status == "PENDIENTE" else "❌")

            if st.button(f"{status_icon} {client['name']} {client['surname']} — DNI: {client['dni'] or '-'} — Tel: {client['phone'] or '-'} — Dir: {client['address'] or '-'} — ${client['fee_value'] or 0:g}/mes — {status}", key=f"name_{client['id']}", use_container_width=True):
                st.session_state.history = client["id"]
                st.experimental_rerun()


if __name__ == "__main__":
    main()