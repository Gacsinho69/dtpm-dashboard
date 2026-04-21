# DTPM Dashboard — Operadores Red Metropolitana Santiago

Dashboard de análisis contractual para operadores del sistema de transporte público de Santiago.

## Stack
- Python 3.12 + Streamlit
- Datos: GTFS DTPM + api.xor.cl + estadísticas DTPM

## Desarrollo local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy VPS (Docker)
```bash
docker build -t dtpm-dashboard .
docker run -d -p 8501:8501 --name dtpm dtpm-dashboard
```

## Deploy Streamlit Cloud
Conectar este repo en share.streamlit.io
