"""Descarga los precios diarios (5 años) de los activos de activos.json y los guarda en precios.json.
Lo ejecuta GitHub Actions cada día. Sin dependencias: solo Python estándar."""
import json, time, urllib.request, urllib.parse, datetime, os

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

def get(url):
    for intento in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print(f"  intento {intento+1} falló: {e}")
            time.sleep(5 * (intento + 1))
    return None

def buscar_simbolo(isin):
    d = get("https://query1.finance.yahoo.com/v1/finance/search?q=" + urllib.parse.quote(isin))
    return [q["symbol"] for q in (d or {}).get("quotes", [])]

def historico(simbolo):
    d = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(simbolo)}?range=5y&interval=1d")
    try:
        res = d["chart"]["result"][0]
    except Exception:
        return None, None
    h = []
    for t, p in zip(res.get("timestamp", []), res["indicators"]["quote"][0]["close"]):
        if p is not None:
            h.append([datetime.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), float(f"{p:.6g}")])
    return res["meta"].get("currency"), h

activos = json.load(open("activos.json", encoding="utf-8"))
previo = json.load(open("precios.json", encoding="utf-8")) if os.path.exists("precios.json") else {"activos": {}}
salida = {"actualizado": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "activos": {}}

for a in activos:
    isin = a["isin"]
    candidatos = [a["simbolo"]] if a.get("simbolo") else buscar_simbolo(isin)
    print(f"{isin}: {candidatos}")
    ok = False
    for s in candidatos:
        moneda, h = historico(s)
        if h and moneda == "EUR":
            salida["activos"][isin] = {"simbolo": s, "nombre": a.get("nombre", s), "moneda": moneda, "h": h}
            print(f"  OK {s}: {len(h)} precios, último {h[-1]}")
            ok = True
            break
        print(f"  {s} descartado (moneda {moneda})")
    if not ok and isin in previo["activos"]:
        salida["activos"][isin] = previo["activos"][isin]
        print("  se mantienen los precios anteriores")

with open("precios.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, separators=(",", ":"))
