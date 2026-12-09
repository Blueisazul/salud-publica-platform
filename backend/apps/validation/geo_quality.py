"""Motor determinista de calidad geografica para registros de establecimientos (F4-02).

Cumple ADR-04 y decisiones del propietario en F4-02:
- Conserva intactas las coordenadas originales (`raw_norte_lat`, `raw_este_lon`).
- Respeta `NORTE = latitud` y `ESTE = longitud` (WGS84 / EPSG:4326).
- `DECLARADA_EN_PERU` nunca se marca mapeable (`is_mappable = False`).
- No corrige ni intercambia coordenadas automaticamente.
- No utiliza centroides territoriales inventados como ubicacion de IPRESS.
- No depende de poligonos IGN (`ST_Contains` reservado a F4-03).
- Diferencia explicitamente error bloqueante, advertencia y anomalia para revision humana.
"""

from __future__ import annotations

import hashlib
import math
import re
from decimal import Decimal

PERU_LAT_MIN = Decimal("-18.5")
PERU_LAT_MAX = Decimal("0.1")
PERU_LON_MIN = Decimal("-81.5")
PERU_LON_MAX = Decimal("-68.5")

ANOMALOUS_DEPT_DISTANCE_THRESHOLD_KM = Decimal("500.00")
EXCESSIVE_OUT_OF_PERU_RATIO = 0.05
EXCESSIVE_OUT_OF_PERU_MIN_SAMPLES = 20

MIN_ACCEPTABLE_DECIMAL_PLACES = 3
DEFAULT_CLUSTER_ROUND_DECIMALS = 6

PLACEHOLDER_ADDRESSES = frozenset(
    {
        "",
        "-",
        "--",
        "---",
        "S/N",
        "SN",
        "S/D",
        "SIN DIRECCION",
        "SIN DIRECCIÓN",
        "NO TIENE",
        "NO ESPECIFICA",
        "NO REGISTRA",
        "ACTUALIZAR",
        "NINGUNA",
        "N/A",
        "NA",
    }
)
MIN_ADDRESS_LENGTH = 8

# Envolventes geograficas aproximadas (min_lat, max_lat, min_lon, max_lon) en WGS84
# de los 25 departamentos oficiales del Peru (codigos UBIGEO 01..25).
# Uso EXCLUSIVO: cribado grueso de anomalias >500 km respecto al departamento declarado
# (NO sustituyen poligonos oficiales IGN de F4-03 ni se usan como centroides de IPRESS).
DEPARTMENT_BBOX_WGS84: dict[str, tuple[float, float, float, float]] = {
    "01": (-7.10, -2.95, -78.80, -77.10),   # AMAZONAS
    "02": (-10.85, -7.95, -78.75, -76.65),  # ANCASH
    "03": (-14.95, -13.15, -73.95, -72.00), # APURIMAC
    "04": (-17.35, -14.60, -75.15, -70.75), # AREQUIPA
    "05": (-15.70, -12.10, -75.20, -72.80), # AYACUCHO
    "06": (-7.85, -4.50, -79.55, -77.70),   # CAJAMARCA
    "07": (-12.15, -11.78, -77.25, -77.05), # CALLAO
    "08": (-15.45, -11.15, -73.95, -70.25), # CUSCO
    "09": (-14.20, -11.90, -75.85, -74.15), # HUANCAVELICA
    "10": (-10.55, -8.30, -77.35, -74.55),  # HUANUCO
    "11": (-15.50, -12.95, -76.55, -74.60), # ICA
    "12": (-12.75, -10.60, -76.60, -73.30), # JUNIN
    "13": (-9.00, -6.90, -79.75, -76.85),   # LA LIBERTAD
    "14": (-7.20, -5.45, -80.70, -79.10),   # LAMBAYEQUE
    "15": (-13.35, -10.20, -77.95, -75.45), # LIMA
    "16": (-8.75, -0.02, -77.90, -69.90),   # LORETO
    "17": (-13.45, -9.85, -72.55, -68.60),  # MADRE DE DIOS
    "18": (-17.85, -15.95, -71.50, -69.95), # MOQUEGUA
    "19": (-11.15, -9.40, -76.75, -74.10),  # PASCO
    "20": (-6.45, -4.05, -81.40, -79.15),   # PIURA
    "21": (-17.35, -12.95, -71.25, -68.65), # PUNO
    "22": (-8.85, -5.35, -77.85, -75.45),   # SAN MARTIN
    "23": (-18.40, -16.75, -71.20, -69.40), # TACNA
    "24": (-4.25, -3.35, -81.10, -80.10),   # TUMBES
    "25": (-11.50, -7.25, -76.05, -70.45),  # UCAYALI
}

_EARTH_RADIUS_KM = 6371.0088


def _collapse_spaces(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def count_raw_decimal_places(raw_value: str) -> int:
    """Cuenta decimales declarados en la cadena numerica sin alterar el valor original."""
    cleaned = raw_value.strip()
    if not cleaned:
        return 0
    if "e" in cleaned.lower():
        try:
            normalized = format(Decimal(cleaned), "f")
        except Exception:
            return 0
        cleaned = normalized
    if "." not in cleaned:
        return 0
    return len(cleaned.split(".", 1)[1])


def is_low_precision_coordinate(raw_lat: str, raw_lon: str) -> bool:
    """Detecta precision insuficiente (<=2 decimales, >1 km de incertidumbre) sin falsos positivos."""
    return (
        count_raw_decimal_places(raw_lat) < MIN_ACCEPTABLE_DECIMAL_PLACES
        or count_raw_decimal_places(raw_lon) < MIN_ACCEPTABLE_DECIMAL_PLACES
    )


def is_within_peru_bbox(lat: Decimal, lon: Decimal) -> bool:
    return PERU_LAT_MIN <= lat <= PERU_LAT_MAX and PERU_LON_MIN <= lon <= PERU_LON_MAX


def is_suspected_lat_lon_swap(lat: Decimal, lon: Decimal) -> bool:
    """Detecta si una coordenada fuera de Peru caeria dentro del bbox al intercambiar ejes."""
    return (not is_within_peru_bbox(lat, lon)) and is_within_peru_bbox(lon, lat)


def rounded_coordinate_key(
    lat: Decimal,
    lon: Decimal,
    *,
    decimals: int = DEFAULT_CLUSTER_ROUND_DECIMALS,
) -> tuple[str, str]:
    """Clave redondeada a 5-6 decimales solo para agrupacion de clusteres (nunca muta raw_*)."""
    fmt = f"{{:.{decimals}f}}"
    return (fmt.format(float(lat)), fmt.format(float(lon)))


def compute_cluster_id(lat_key: str, lon_key: str, *, decimals: int = DEFAULT_CLUSTER_ROUND_DECIMALS) -> str:
    """Genera un identificador determinista de cluster (ej. CL6-a1b2c3d4e5f6)."""
    digest = hashlib.sha256(f"{lat_key},{lon_key}".encode("ascii")).hexdigest()[:12]
    return f"CL{decimals}-{digest}"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distancia geodesica aproximada (Haversine, km) entre dos puntos WGS84."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * (math.sin(dlambda / 2.0) ** 2)
    )
    return 2.0 * _EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def distance_to_declared_department_km(
    lat: Decimal,
    lon: Decimal,
    ubigeo: str,
) -> Decimal | None:
    """Calcula distancia minima (km) desde (lat, lon) al bbox del departamento declarado.

    Devuelve 0.00 si la coordenada cae dentro del bbox aproximado del departamento.
    Devuelve None si el prefijo UBIGEO no corresponde a un departamento oficial (01..25).
    Este calculo sirve como detector de anomalias (>500 km) y NO como prueba automatica
    concluyente ni como sustitucion de poligonos IGN (F4-03).
    """
    dept_code = (ubigeo or "").strip()[:2]
    bbox = DEPARTMENT_BBOX_WGS84.get(dept_code)
    if bbox is None:
        return None
    min_lat, max_lat, min_lon, max_lon = bbox
    lat_f = float(lat)
    lon_f = float(lon)
    clamped_lat = min(max(lat_f, min_lat), max_lat)
    clamped_lon = min(max(lon_f, min_lon), max_lon)
    if clamped_lat == lat_f and clamped_lon == lon_f:
        return Decimal("0.00")
    dist = haversine_km(lat_f, lon_f, clamped_lat, clamped_lon)
    return Decimal(f"{dist:.2f}")


def evaluate_address_completeness(address_raw: str) -> tuple[str, str, str] | None:
    """Detecta direcciones vacias, placeholder o demasiado cortas como advertencia no bloqueante."""
    cleaned = _collapse_spaces(address_raw)
    upper = cleaned.upper()
    if upper in PLACEHOLDER_ADDRESSES:
        return (
            "INCOMPLETE_ADDRESS",
            "MEDIA",
            f"Direccion ausente o placeholder ({address_raw!r}); requiere revision antes de publicacion.",
        )
    if len(cleaned) < MIN_ADDRESS_LENGTH:
        return (
            "INCOMPLETE_ADDRESS",
            "BAJA",
            f"Direccion potencialmente incompleta (<{MIN_ADDRESS_LENGTH} caracteres): {cleaned!r}.",
        )
    return None
