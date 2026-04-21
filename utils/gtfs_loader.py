import requests, zipfile, io, os
import pandas as pd

GTFS_URL = "https://www.dtpm.cl/descargas/gtfs/gtfs.zip"

# Rutas por Unidad de Servicio — extraídas de contratos LP CUV 001/2019
RUTAS_POR_US = {
    "US1": ["105", "155", "126", "410", "410e", "410s", "722", "801",
            "303", "307", "808", "809", "810", "811", "814", "817",
            "818", "818e", "824", "825", "826", "829", "829e", "D70"],
    "US2": ["102", "124", "126", "712", "802", "802N", "806e", "812",
            "819", "C18", "F02", "F05", "F09", "F12", "F13", "F15",
            "F18", "F20", "F25c", "F26e"],
    "US3": ["S04", "114", "314", "051", "052", "F01", "F01c", "F03",
            "F07", "F08", "F10", "F11", "F13", "F13c", "F16", "F16c",
            "F24", "F29c", "F37", "F39"],
    "US4": ["503", "506", "507", "508", "511", "512", "513", "514",
            "515", "516", "519", "520", "506c", "507c", "508c",
            "514c", "516c", "519c", "D04"],
    "US5": ["103", "107", "107c", "117c", "405c", "406", "406c",
            "409", "411", "420", "103c", "041", "043", "043c",
            "507", "507c", "508", "510", "511", "312", "314",
            "D15", "D17", "D19", "D20"],
    "US6": ["401", "402", "403", "404", "412", "413a", "414",
            "420", "428", "429", "401c", "402c", "403c", "412c",
            "413c", "418", "422c", "426", "428c", "430c", "486"],
}

COLORES_US = {
    "US1": "#1F497D",
    "US2": "#2E74B5",
    "US3": "#1E7E34",
    "US4": "#7030A0",
    "US5": "#2E7D32",
    "US6": "#6A0080",
}

EMPRESAS = {
    "US1": "Buses Alfa S.A.",
    "US2": "Buses Omega S.A.",
    "US3": "Santiago Transporte Urbano S.A.",
    "US4": "RBU Santiago S.A.",
    "US5": "Santiago Transporte Urbano S.A.",
    "US6": "RBU Santiago S.A.",
}

def descargar_gtfs(cache_dir="data/gtfs"):
    os.makedirs(cache_dir, exist_ok=True)
    cache_file = os.path.join(cache_dir, "gtfs_cache.zip")
    if not os.path.exists(cache_file):
        r = requests.get(GTFS_URL, timeout=60)
        with open(cache_file, "wb") as f:
            f.write(r.content)
    return cache_file

def cargar_gtfs(cache_dir="data/gtfs"):
    cache_file = descargar_gtfs(cache_dir)
    tablas = {}
    with zipfile.ZipFile(cache_file) as zf:
        for nombre in zf.namelist():
            if nombre.endswith(".txt"):
                key = nombre.replace(".txt", "")
                tablas[key] = pd.read_csv(zf.open(nombre), dtype=str, low_memory=False)
    return tablas

def rutas_de_us(gtfs: dict, us: str) -> pd.DataFrame:
    prefijos = [r.lower() for r in RUTAS_POR_US.get(us, [])]
    routes = gtfs.get("routes", pd.DataFrame())
    if routes.empty or "route_short_name" not in routes.columns:
        return routes
    mask = routes["route_short_name"].str.lower().isin(prefijos)
    return routes[mask]

def shapes_de_us(gtfs: dict, us: str) -> pd.DataFrame:
    rutas = rutas_de_us(gtfs, us)
    if rutas.empty:
        return pd.DataFrame()
    trips = gtfs.get("trips", pd.DataFrame())
    shapes = gtfs.get("shapes", pd.DataFrame())
    if trips.empty or shapes.empty:
        return pd.DataFrame()
    route_ids = rutas["route_id"].unique()
    shape_ids = trips[trips["route_id"].isin(route_ids)]["shape_id"].unique()
    return shapes[shapes["shape_id"].isin(shape_ids)]
