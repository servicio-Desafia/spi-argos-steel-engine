import math

class ArgosSteelEngineExpert:
    """
    Motor Algorítmico Enterprise para Steel Framing (AISI S240/S400 Compliant).
    Incluye rutinas de diseño para mitigación sísmica (Strapping, Web Stiffeners, Hold-Downs).
    """
    def __init__(self):
        self.catalogo_perfiles = {
            "C90_estructural": {"tipo": "Montante", "ancho": 90, "calibre": 0.9, "peso_ml": 1.25},
            "U90_track": {"tipo": "Canal", "ancho": 92, "calibre": 0.9, "peso_ml": 1.10},
            "Pletina_100mm": {"tipo": "Fleje Diag", "ancho": 100, "calibre": 0.9, "peso_ml": 0.8}
        }
        
        self.fijaciones = {
            "tornillo_panel": "Tornillo #8 x 1-1/4' Wafer Head",
            "tornillo_estructural": "Tornillo #10 x 3/4' Hex Autoperforante",
            "anclaje_base": "Anclaje Expansión 1/2' x 3-3/4' Hilti/Simpson",
            "hold_down": "Conector Sísmico HDQ-8 (Tracción > 4 Toneladas)"
        }

    def procesar_lote_json(self, json_data):
        muros_procesados = []
        totales = {"ml_canales": 0.0, "und_montantes_24": 0, "und_tornillos": 0, "und_anclajes": 0, "und_hold_downs": 0, "ml_flejes": 0.0, "und_stiffeners": 0}
        
        for muro in json_data:
            muro_id = muro.get("muro_id", "Unknown")
            long_m = float(muro.get("long_m", 0))
            alto_m = float(muro.get("alto_m", 2.4))
            es_estructural = muro.get("es_estructural", True)
            aperturas = muro.get("aperturas", [])
            
            res = self.calcular_muro(muro_id, long_m, alto_m, es_estructural, aperturas)
            muros_procesados.append(res)
            
            # Acumuladores
            totales["ml_canales"] += res["ml_canales"]
            totales["und_montantes_24"] += res["und_montantes"]
            totales["und_tornillos"] += res["und_tornillos"]
            totales["und_anclajes"] += res["und_anclajes"]
            totales["und_hold_downs"] += res["und_hold_downs"]
            totales["ml_flejes"] += res["ml_flejes"]
            totales["und_stiffeners"] += res["und_stiffeners"]
            
        return {"reporte_muros": muros_procesados, "totales": totales}

    def calcular_muro(self, muro_id, longitud_m, altura_m, es_estructural, aperturas):
        separacion_m = 0.40 if es_estructural else 0.60
        ml_canales = longitud_m * 2
        cantidad_montantes = math.ceil(longitud_m / separacion_m) + 1
        
        tornillos = cantidad_montantes * 4
        anclajes = math.ceil(longitud_m / 1.2) + 1 if es_estructural else math.ceil(longitud_m / 2.0)
        
        hold_downs = 2 if es_estructural else 0
        ml_flejes = 0.0
        
        # Cross Strapping (Cruces de San Andrés) para muros de corte ciegos
        if es_estructural and not aperturas and longitud_m >= 1.2:
            hipotenusa = math.sqrt(longitud_m**2 + altura_m**2)
            ml_flejes += hipotenusa * 2 # Cruz completa
            tornillos += 40 # 10 tornillos por nodo de fleje x 4 nodos
            
        stiffeners = 0
        
        for app in aperturas:
            ancho = app.get('ancho_m', 0)
            tipo = app.get('tipo', 'hueco')
            
            # Box Header
            ml_canales += (ancho + 0.4) * 2
            cantidad_montantes += 4 # 2 Kings + 2 Jacks
            
            # AISI S400: Rigidizadores de alma (Web Stiffeners) en apoyos de Dintel
            stiffeners += 2
            tornillos += 16 # 8 tornillos por stiffener
            
            # Cripples
            cripples = int(ancho / separacion_m) * 2
            cantidad_montantes += cripples * 0.5 # Aproximación en tiras largas
            tornillos += cripples * 4
            
            if tipo == 'ventana':
                ml_canales += ancho # Sill track
            elif tipo == 'puerta':
                ml_canales -= ancho
                anclajes += 2 # Extra en jambas
                
        return {
            "muro_id": muro_id,
            "es_estructural": es_estructural,
            "ml_canales": round(ml_canales, 2),
            "und_montantes": math.ceil(cantidad_montantes),
            "ml_flejes": round(ml_flejes, 2),
            "und_stiffeners": stiffeners,
            "und_tornillos": tornillos,
            "und_anclajes": anclajes,
            "und_hold_downs": hold_downs
        }
