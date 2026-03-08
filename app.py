from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import json
import uvicorn
from argos_steel_engine import ArgosSteelEngineExpert

app = FastAPI(title="Argos Steel Engine API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = ArgosSteelEngineExpert()

class Apertura(BaseModel):
    tipo: str
    ancho_m: float

class MuroInput(BaseModel):
    muro_id: str
    long_m: float
    alto_m: float
    es_estructural: bool = True
    aperturas: List[Apertura] = []

@app.post("/api/calculate")
async def calculate_bom(muros: List[MuroInput]):
    # Convert Pydantic models to dicts for the engine
    dict_muros = [muro.model_dump() for muro in muros]
    resultado = engine.procesar_lote_json(dict_muros)
    return resultado

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)
