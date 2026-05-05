import datetime
import random
import json
import os
import sys
import atexit

PH_MIN = 6.5
PH_MAX = 8.5
SST_MAX = 100.0
CLOROFILA_MAX = 50.0
COLIFORMES_MAX = 200.0
ICAM_MIN = 40.0
alertas_detalladas = []
BASE_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))
DATA_PATH = os.path.join(BASE_DIR, 'pagina', 'data', 'reportes.json')

def registrar_alerta(param, tipo, valor, id_reporte):
  ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
  alertas_detalladas.append({
    "reporte_id": id_reporte,
    "timestamp": ts,
    "param": param,
    "tipo": tipo,
    "valor": valor,
  })

def medir_ph(id_reporte):
  ph = round(random.uniform(0, 14), 2)
  if ph < PH_MIN:
    print(f"alerta: nivel de ph bajo:{ph}")
    registrar_alerta("ph", "bajo", ph, id_reporte)
  elif ph > PH_MAX:
    print(f"alerta: nivel de ph alto:{ph}")
    registrar_alerta("ph", "alto", ph, id_reporte)
  else:
    print(f"nivel de ph normal:{ph}")
  return ph

def medir_solidos_suspen_total(id_reporte):
  solidos_suspen_total = round(random.uniform(0, 1000), 2)
  if solidos_suspen_total > SST_MAX:
    print(f"alerta Solidos suspendidos totales alto {solidos_suspen_total}")
    registrar_alerta("Solidos suspendidos totales", "alto", solidos_suspen_total, id_reporte)
  else:
    print(f"nivel de Solidos suspendidos totales normal {solidos_suspen_total}")
  return solidos_suspen_total

def medir_clorofila_a(id_reporte):
  clorofila_a = round(random.uniform(0, 100), 2)
  if clorofila_a > CLOROFILA_MAX:
    print(f"alerta: clorofila a alto:{clorofila_a}")
    registrar_alerta("clorofila a", "alto", clorofila_a, id_reporte)
  else:
    print(f"nivel de clorofila a normal:{clorofila_a}")
  return clorofila_a

def medir_coliformes(id_reporte):
  coliformes = round(random.uniform(0, 5000), 2)
  if coliformes > COLIFORMES_MAX:
    print(f"alerta: coliformes alto:{coliformes}")
    registrar_alerta("coliformes", "alto", coliformes, id_reporte)
  else:
    print(f"nivel de coliformes normal:{coliformes}")
  return coliformes

def medir_icam(id_reporte):
  icam = round(random.uniform(0, 100), 2)

  if icam < ICAM_MIN:
    print(f"alerta: icam bajo:{icam}")
    registrar_alerta("icam", "bajo", icam, id_reporte)
  else:
    print(f"nivel de icam normal:{icam}")
  return icam 

def clasificar_icam(v):
  try:
    x = float(v)
  except Exception:
    return ""
  if x >= 80:
    return "Excelente"
  if x >= 60:
    return "Buena"
  if x >= 40:
    return "Regular"
  if x >= 20:
    return "Mala"
  return "Muy mala"

def estado_param(nombre, v):
  if nombre == "ph":
    if v < PH_MIN:
      return "BAJO"
    if v > PH_MAX:
      return "ALTO"
    return "Normal"
  if nombre == "sst":
    return "ALTO" if v > SST_MAX else "Normal"
  if nombre == "cl":
    return "ALTO" if v > CLOROFILA_MAX else "Normal"
  if nombre == "coli":
    return "ALTO" if v > COLIFORMES_MAX else "Normal"
  if nombre == "icam":
    return clasificar_icam(v)
  return ""

def mostrar_reporte_actual():
  if not reporte:
    print("sin reportes")
    return
  r = reporte[-1]
  print(f"\nNumero de reporte #{r['id']}")
  print(f"  pH: {r['ph']}")
  print(f"  Solidos suspendidos totales {r['solidos_suspen_total']}")
  print(f"  Clorofila A: {r['clorofila_a']}")
  print(f"  Coliformes: {r['coliformes']}")
  print(f"  ICAM: {r['icam']}")

def mostrar_alertas_actuales():
  if not reporte:
    print("sin alertas")
    return
  current_id = reporte[-1]['id']
  encontradas = [a for a in alertas_detalladas if a.get("reporte_id") == current_id]
  if not encontradas:
    print("sin alertas")
  else:
    for a in encontradas:
      print(f"Reporte #{a['reporte_id']} - {a['timestamp']} - {a['param']} {a['tipo']}: {a['valor']}")

def mostrar_alertas_pasadas():
  if not reporte:
    print("sin alertas")
    return
  current_id = reporte[-1]['id']
  encontradas = [a for a in alertas_detalladas if a.get("reporte_id") != current_id]
  if not encontradas:
    print("sin alertas")
  else:
    for a in encontradas:
      print(f"Reporte #{a['reporte_id']} - {a['timestamp']} - {a['param']} {a['tipo']}: {a['valor']}")

def exportar_reportes_json():
  destino = DATA_PATH
  os.makedirs(os.path.dirname(destino), exist_ok=True)
  datos = []
  for r in reporte:
    fecha = str(r.get('timestamp', ''))
    fecha = fecha.split(' ')[0] if fecha else ''
    datos.append({
      'id': r.get('id'),
      'fecha': fecha,
      'ph': r.get('ph'),
      'sst': r.get('solidos_suspen_total'),
      'clorofila': r.get('clorofila_a'),
      'coliformes': r.get('coliformes'),
      'icam': r.get('icam'),
    })
  try:
    if datos:
      with open(destino, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=True, indent=2)
  except Exception as e:
    print('error al escribir reportes.json', e)

def _persistir_al_salir():
  exportar_reportes_json()

atexit.register(_persistir_al_salir)

def cargar_reportes_json():
  global reporte, reporte_id_seq
  destino = DATA_PATH
  try:
    if os.path.exists(destino):
      with open(destino, 'r', encoding='utf-8') as f:
        datos = json.load(f)
      reporte = []
      max_id = 0
      for d in datos:
        nuevo = {
          "id": d.get("id"),
          "timestamp": (d.get("fecha") or "") + " 00:00:00",
          "ph": d.get("ph"),
          "solidos_suspen_total": d.get("sst"),
          "clorofila_a": d.get("clorofila"),
          "coliformes": d.get("coliformes"),
          "icam": d.get("icam"),
        }
        reporte.append(nuevo)
        if isinstance(nuevo.get("id"), int) and nuevo["id"] > max_id:
          max_id = nuevo["id"]
      reporte_id_seq = (max_id + 1) if max_id else 1
  except Exception:
    pass

def buscar_y_mostrar_reporte():
  print("\nbuscar reporte por numero:")
  try:
    buscado = int(input("ingrese el numero de reporte: "))
  except ValueError:
    print("\nopcion no valida")
    return
  encontrado = None
  for r in reporte:
    if r.get("id") == buscado:
      encontrado = r
      break
  if encontrado:
    print(f"\nReporte #{encontrado['id']} - {encontrado['timestamp']}")
    print(f"  pH: {encontrado['ph']}")
    print(f"  Solidos suspendidos totales {encontrado['solidos_suspen_total']}")
    print(f"  Clorofila A: {encontrado['clorofila_a']}")
    print(f"  Coliformes: {encontrado['coliformes']}")
    print(f"  ICAM: {encontrado['icam']}")
    print("\nalertas:")
    encontradas = [a for a in alertas_detalladas if a.get("reporte_id") == buscado]
    if not encontradas:
      print("sin alertas para ese reporte")
    else:
      for a in encontradas:
        print(f"Reporte #{a['reporte_id']} - {a['timestamp']} - {a['param']} {a['tipo']}: {a['valor']}")
  else:
    print("reporte no encontrado")

def imprimir_resumen():
  if not reporte:
    print("sin reportes")
    return
  datos_ph = [r.get("ph") for r in reporte]
  datos_sst = [r.get("solidos_suspen_total") for r in reporte]
  datos_cl = [r.get("clorofila_a") for r in reporte]
  datos_coli = [r.get("coliformes") for r in reporte]
  datos_icam = [r.get("icam") for r in reporte]
  def metricas(nombre, vals, mn=None, mx=None):
    vals = [v for v in vals if isinstance(v, (int, float))]
    if not vals:
      print(f"{nombre}: sin datos")
      return
    n = len(vals)
    prom = sum(vals)/n
    minimo = min(vals)
    maximo = max(vals)
    print(f"{nombre}: n={n}, promedio={prom:.2f}, min={minimo:.2f}, max={maximo:.2f}")
    if mn is not None:
      bajos = sum(1 for v in vals if v < mn)
      print(f"  debajo del minimo {bajos}")
    if mx is not None:
      altos = sum(1 for v in vals if v > mx)
      print(f"  por encima del maximo {altos}")
  metricas("pH", datos_ph, PH_MIN, PH_MAX)
  metricas("Solidos suspendidos totales", datos_sst, None, SST_MAX)
  metricas("Clorofila A", datos_cl, None, CLOROFILA_MAX)
  metricas("Coliformes", datos_coli, None, COLIFORMES_MAX)
  metricas("ICAM", datos_icam, ICAM_MIN, None)
  total_alertas = len(alertas_detalladas)
  por_param = {}
  for a in alertas_detalladas:
    key = f"{a['param']} {a['tipo']}"
    por_param[key] = por_param.get(key, 0) + 1
  print("\nAlertas")
  print(f"  total: {total_alertas}")
  if por_param:
    for k, v in por_param.items():
      print(f"  {k}: {v}")

def ciudadano_ver_estado():
  if not reporte:
    print("sin reportes")
    return
  r = reporte[-1]
  vals = {
    "ph": r["ph"],
    "sst": r["solidos_suspen_total"],
    "cl": r["clorofila_a"],
    "coli": r["coliformes"],
    "icam": r["icam"],
  }
  estados = {k: estado_param(k, v) for k, v in vals.items()}
  print("\nEstado del agua ultimo reporte:")
  for etiqueta, clave in (
    ("pH", "ph"),
    ("Solidos suspendidos totales", "sst"),
    ("Clorofila A", "cl"),
    ("Coliformes", "coli"),
    ("ICAM", "icam"),
  ):
    print(f"  {etiqueta}: {vals[clave]} ({estados[clave]})")
  reglas = [
    ("ph", lambda s: s != "Normal", "actividades acuaticas por pH fuera de rango"),
    ("sst", lambda s: s == "ALTO", "inmersion por turbidez"),
    ("cl", lambda s: s == "ALTO", "contacto por proliferacion de algas"),
    ("coli", lambda s: s == "ALTO", "consumir agua y contacto directo"),
    ("icam", lambda s: s in ("Mala", "Muy mala"), "actividades en el area por calidad deficiente"),
  ]
  recs = [base for key, cond, base in reglas if cond(estados[key])]
  print("\nRecomendaciones:")
  if recs:
    for m in recs:
      if len(recs) == 1:
        print(f"  - Precaucion: {m}")
      else:
        print(f"  - Evitar {m}")
  else:
    print("  Mantener practicas de cuidado habituales condiciones aceptables")

def buscar_ph():
  buscar_parametro("ph", "ph")

def buscar_sst():
  buscar_parametro("solidos_suspen_total", "solidos suspendidos totales")

def buscar_cl():
  buscar_parametro("clorofila_a", "clorofila A")

def buscar_coli():
  buscar_parametro("coliformes", "coliformes")
    
def buscar_icam():
  buscar_parametro("icam", "ICAM")

def buscar_parametro(clave, etiqueta):
  print(f"\nbuscar {etiqueta} por numero de reporte:")
  try:
    buscado = int(input("ingrese el numero de reporte: "))
  except ValueError:
    print("\nopcion no valida")
    return
  encontrado = next((r for r in reporte if r.get("id") == buscado), None)
  if encontrado:
    print(f"\n{etiqueta} para el reporte #{encontrado['id']}: {encontrado.get(clave)}")
  else:
    print("reporte no encontrado")

def submenu_param(etiqueta, valores, buscar_cb):
  print(f"\n 1. ver {etiqueta} actual:")
  print(f" 2. buscar {etiqueta} pasados:")
  try:
    opcion4 = int(input("ingrese la opcion que desea ver: "))
  except ValueError:
    print("\nopcion no valida")
    return
  except (EOFError, KeyboardInterrupt):
    print("\nsaliendo del submenu")
    return
  if opcion4 == 1:
    print(f"\n{etiqueta} actual:")
    if not valores:
      print("sin datos")
    else:
      print(valores[-1])
  elif opcion4 == 2:
    buscar_cb()
  else:
    print("\nopcion no valida")

reporte = []
reporte_id_seq = 1
cargar_reportes_json()
ph = []
solidos_suspen_total = []
clorofila_a = []
coliformes = []
icam = []

print("Bienvenido al sistema de monitoreo de la Cienaga de la Virgen")
print("\nUsted es:")
opcion = 0
while opcion != 5:
  print("1. Administrador")
  print("2. Investigador")
  print("3. Auxiliar ambiental")
  print("4. Ciudadano")
  print("5. Salir")
  try:
    opcion = int(input("ingrese la opcion que desea ver: "))
  except ValueError:
    print("\nopcion no valida")
    continue
  except (EOFError, KeyboardInterrupt):
    print("\nsaliendo del programa")
    break
  if opcion == 1:
    print("1. ver reporte")
    print("2. ver reportes pasados")
    print("3. ver alertas ")
    print("4. ver alertas pasadas")
    try:
      opcion2 = int(input("ingrese la opcion que desea ver: "))
    except ValueError:
      print("\nopcion no valida")
      continue
    except (EOFError, KeyboardInterrupt):
      print("\nsaliendo del submenu")
      continue
    if opcion2 == 1:
      print("\nreporte:")
      id_actual = reporte_id_seq
      ph.append(medir_ph(id_actual))
      solidos_suspen_total.append(medir_solidos_suspen_total(id_actual))
      clorofila_a.append(medir_clorofila_a(id_actual))
      coliformes.append(medir_coliformes(id_actual))
      icam.append(medir_icam(id_actual))

      nuevo = {
        "id": id_actual,
        "timestamp": datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "ph": ph[-1],
        "solidos_suspen_total": solidos_suspen_total[-1],
        "clorofila_a": clorofila_a[-1],
        "coliformes": coliformes[-1],
        "icam": icam[-1],
      }
      reporte.append(nuevo)
      exportar_reportes_json()
      print(f"\nNumero de reporte #{nuevo['id']}")
      reporte_id_seq += 1
    elif opcion2 == 2:
      buscar_y_mostrar_reporte()
    elif opcion2 == 3:
      mostrar_alertas_actuales()
    elif opcion2 == 4:
      print("\nbuscar alertas por numero de reporte:")
      try:
        buscado = int(input("ingrese el numero de reporte: "))
      except ValueError:
        print("\nopcion no valida")
        continue
      except (EOFError, KeyboardInterrupt):
        print("\nsaliendo del submenu")
        continue
      encontradas = [a for a in alertas_detalladas if a.get("reporte_id") == buscado]
      if not encontradas:
        print("sin alertas para ese reporte")
      else:
        for a in encontradas:
          print(f"Reporte #{a['reporte_id']} - {a['timestamp']} - {a['param']} {a['tipo']}: {a['valor']}")
    else:
      print("\nopcion no valida")
        
  elif opcion == 2:
    print("1. ver reporte actual")
    print("2. ver alertas actuales")
    print("3. ver alertas pasadas")
    print("4. buscar reporte por numero")
    print("5. ver resumen")
    try:
      opcion2 = int(input("ingrese la opcion que desea ver: "))
    except ValueError:
      print("\nopcion no valida")
      continue
    except (EOFError, KeyboardInterrupt):
      print("\nsaliendo del submenu")
      continue
    if opcion2 == 1:
      print("\nreporte:")
      mostrar_reporte_actual()
    elif opcion2 == 2:
      mostrar_alertas_actuales()
    elif opcion2 == 3:
      mostrar_alertas_pasadas()
    elif opcion2 == 4:
      buscar_y_mostrar_reporte()
    elif opcion2 == 5:
      print("\nresumen:")
      imprimir_resumen()

  elif opcion == 3:
    print("1. ver reporte actual")
    print("2. ver alertas actuales")
    print("3. ver alertas pasadas")
    print("4. ver reportes pasados")
    print("5. ver sustancias por separado")
    try:
      opcion2 = int(input("ingrese la opcion que desea ver: "))
    except ValueError:
      print("\nopcion no valida")
      continue
    except (EOFError, KeyboardInterrupt):
      print("\nsaliendo del submenu")
      continue
    if opcion2 == 1:
      print("\nreporte:")
      mostrar_reporte_actual()
    elif opcion2 == 2:
      print("\nalertas actuales:")
      mostrar_alertas_actuales()
    elif opcion2 == 3:
      print("\nalertas pasadas:")
      mostrar_alertas_pasadas()
    elif opcion2 == 4:
      buscar_y_mostrar_reporte()
    elif opcion2 == 5:
      print("\nsustancias por separado:")
      print("1. ph")
      print("2. solidos suspendidos totales")
      print("3. clorofila A")
      print("4. coliformes")
      print("5. ICAM")
      try:
        opcion3 = int(input("ingrese la opcion que desea ver: "))
      except ValueError:
        print("\nopcion no valida")
        continue
      except (EOFError, KeyboardInterrupt):
        print("\nsaliendo del submenu")
        continue
      if opcion3 == 1:
        submenu_param("ph", ph, buscar_ph)
      elif opcion3 == 2:
        submenu_param("solidos suspendidos totales", solidos_suspen_total, buscar_sst)
      elif opcion3 == 3:
        submenu_param("clorofila A", clorofila_a, buscar_cl)
      elif opcion3 == 4:
        submenu_param("coliformes", coliformes, buscar_coli)
      elif opcion3 == 5:
        submenu_param("ICAM", icam, buscar_icam)
      else:
        print("\nopcion no valida")
  elif opcion == 4:
    print("\nCiudadano")
    ciudadano_ver_estado()
  else:
    print("\nopcion no valida")
if opcion == 5:
  print("saliendo del programa")