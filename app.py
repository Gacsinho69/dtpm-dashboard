import streamlit as st

st.set_page_config(
    page_title="DTPM — Operadores Red Metropolitana",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded",
)

from utils.contratos import CONTRATOS

st.sidebar.image("https://www.dtpm.cl/templates/dtpm/images/logo_dtpm.svg", width=160)
st.sidebar.title("Red Metropolitana")
st.sidebar.caption("Contratos LP CUV 001/2019")

us_sel = st.sidebar.selectbox(
    "Seleccionar operador",
    list(CONTRATOS.keys()),
    format_func=lambda x: f"{x} — {CONTRATOS[x]['empresa'].split()[1]}"
)

c = CONTRATOS[us_sel]

# ── Header ──────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    st.title(f"🚌 {us_sel} — {c['empresa']}")
    st.caption(f"{c['resolucion']}  ·  {c['licitacion']}  ·  Firmado {c['firma']}")

with col2:
    st.metric("Plazo base", f"{c['plazo_base_años']} años")

st.divider()

# ── Métricas principales ─────────────────────────────────────────────────────
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Zona", c["zona"].split(" de ")[0])
m2.metric("N° rutas", c["n_rutas"])
m3.metric("Flota FOB est.", f"{c['flota_fob_est']} buses")
m4.metric("Flota FR est.", f"{c['flota_fr_est']} buses")
m5.metric("Disponib. mínima", f"{int(c['fob_minima_pct']*100)}%")

st.divider()

# ── Vida útil diesel ─────────────────────────────────────────────────────────
st.subheader("Vida útil de la flota diesel")

col1, col2 = st.columns(2)
with col1:
    st.info(
        f"**Límite contractual (Apéndice N°4, Tabla 1)**\n\n"
        f"- Kilometraje máximo: **{c['vida_util_diesel_km']:,.0f} km**\n"
        f"- Antigüedad máxima: **{c['vida_util_diesel_años']} años** desde fabricación\n\n"
        f"_Se aplica lo que ocurra primero._"
    )

with col2:
    import pandas as pd
    años_inscripcion = list(range(2016, 2023))
    km_año = 95_000
    data = []
    for año in años_inscripcion:
        km_1m = año + (1_000_000 / km_año)
        año_ant = año + c["vida_util_diesel_años"]
        salida = min(km_1m, año_ant)
        restante = salida - 2026
        data.append({
            "Año inscripción": str(año),
            "Sale por km": f"~{km_1m:.0f}",
            "Sale por edad": str(año_ant),
            "Salida estimada": f"~{salida:.0f}",
            "Años restantes (2026)": f"{max(0, restante):.1f}",
        })
    df = pd.DataFrame(data)
    st.dataframe(df, hide_index=True, use_container_width=True)

st.caption(
    "⚠️ Los buses que salen **ahora** (2026) tienen motores Euro III/V (OM 906, OM 926, DC11). "
    "Los motores Euro VI (OM 936, DC09) ingresaron desde 2018 — alcanzan 1M km entre 2028 y 2033."
)

st.divider()

# ── Umbrales contractuales ────────────────────────────────────────────────────
st.subheader("Umbrales contractuales")

col1, col2 = st.columns(2)
with col1:
    st.warning(
        f"**ICFP mínimo (APO1)**\n\n"
        f"El Concesionario debe mantener al menos el **{int(c['icfp_minimo_pct']*100)}%** "
        f"de kilómetros válidos sobre los programados. "
        f"Si cae bajo este umbral, el ingreso mensual se reduce proporcionalmente.\n\n"
        f"Con flota FOB estimada de **{c['flota_fob_est']} buses**, el máximo permitido "
        f"fuera de servicio es **{int(c['flota_fob_est'] * (1 - c['icfp_minimo_pct']))} buses** simultáneamente."
    )

with col2:
    import plotly.graph_objects as go
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=c["icfp_minimo_pct"] * 100,
        title={"text": "Umbral ICFP mínimo (%)"},
        gauge={
            "axis": {"range": [60, 100]},
            "bar": {"color": c["color"]},
            "steps": [
                {"range": [60, c["icfp_minimo_pct"] * 100], "color": "#ffcccc"},
                {"range": [c["icfp_minimo_pct"] * 100, 100], "color": "#ccffcc"},
            ],
            "threshold": {
                "line": {"color": "red", "width": 4},
                "thickness": 0.75,
                "value": c["icfp_minimo_pct"] * 100,
            },
        },
    ))
    fig.update_layout(height=250, margin=dict(t=30, b=0))
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ── Extensiones del contrato ──────────────────────────────────────────────────
st.subheader("Régimen de extensión del contrato")
st.write(
    "El contrato puede extenderse más allá del plazo base de 12 años si el Concesionario "
    "cumple **6 indicadores simultáneamente** durante los 24 meses previos a cada instancia de revisión "
    "(Cláusula 1.8.2.1):"
)

indicadores = [
    ("ICFP", f"≥ EC_ICFP (mín. {int(c['icfp_minimo_pct']*100)}%)", "Cumplimiento de frecuencia y plazas"),
    ("IC_Mantenimiento", "≥ EC_Mantenimiento", "Buses con certificación de mantenimiento vigente"),
    ("Indicador de Espera", "≥ EC_Espera", "Tiempo de espera del usuario"),
    ("Indicador de Puntualidad", "≥ EC_Puntualidad", "Cumplimiento de horarios"),
    ("Expediciones no válidas", "85% días hábiles bajo el límite", "Control de expediciones fallidas"),
    ("Indicador de Evasión", "≤ EC_Evasión", "Porcentaje de evasión de pago"),
]

cols = st.columns(3)
for i, (nombre, umbral, descripcion) in enumerate(indicadores):
    with cols[i % 3]:
        st.metric(nombre, umbral, delta=descripcion, delta_color="off")

st.divider()
st.caption(
    "Fuente: Contrato de Concesión de Uso de Vías LP CUV 001/2019 — "
    f"{c['resolucion']} — Ministerio de Transportes y Telecomunicaciones. "
    "Datos de flota son estimaciones; valores exactos en Ficha Técnica (Apéndice N°5) de cada contrato."
)
