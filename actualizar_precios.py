"""Descarga los precios de cierre de los activos de activos.json desde EODHD (plan gratuito)
y los añade a precios.json. Lo ejecuta GitHub Actions cada día.
Necesita la clave de EODHD en el secret EODHD_KEY. Solo Python estándar.

El plan gratuito da 20 llamadas/día y 1 año de histórico: se usa 1 llamada por activo,
y el histórico se va acumulando en precios.json día a día."""
import json, os, time, datetime, urllib.request, urllib.parse

KEY = os.environ.get("EODHD_KEY", "").strip()
if not KEY:
    raise SystemExit("Falta la clave EODHD_KEY (Settings → Secrets and variables → Actions)")

def get(url):
    for intento in range(2):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print(f"  intento {intento+1} falló: {str(e).replace(KEY, '***')}")
            time.sleep(5)
    return None

activos = json.load(open("activos.json", encoding="utf-8"))
try:
    previo = json.load(open("precios.json", encoding="utf-8"))
except Exception:
    previo = {"activos": {}}

hoy = datetime.date.today()
salida = {"actualizado": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "activos": {}}

for a in activos:
    isin, tk = a["isin"], a["eodhd"]
    antes = {d: p for d, p in previo["activos"].get(isin, {}).get("h", [])}
    desde = (max(antes) if antes else str(hoy - datetime.timedelta(days=365)))
    desde = str(datetime.date.fromisoformat(desde) - datetime.timedelta(days=7))
    url = f"https://eodhd.com/api/eod/{urllib.parse.quote(tk)}?" + urllib.parse.urlencode(
        {"api_token": KEY, "fmt": "json", "from": desde, "order": "a"})
    d = get(url)
    nuevos = 0
    if isinstance(d, list):
        for fila in d:
            p = fila.get("adjusted_close") or fila.get("close")
            if fila.get("date") and p:
                antes[fila["date"]] = float(f"{p:.6g}")
                nuevos += 1
    else:
        print(f"  respuesta inesperada para {tk}: {str(d)[:200]}")
    limite = str(hoy - datetime.timedelta(days=5 * 366))
    h = [[k, v] for k, v in sorted(antes.items()) if k >= limite]
    print(f"{isin} ({tk}): {nuevos} precios recibidos, {len(h)} en total, último {h[-1] if h else '—'}")
    if h:
        salida["activos"][isin] = {"simbolo": tk, "nombre": a.get("nombre", tk), "moneda": "EUR", "h": h}

if not salida["activos"]:
    raise SystemExit("No se ha podido descargar ningún precio; no se modifica precios.json")

with open("precios.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, separators=(",", ":"))
