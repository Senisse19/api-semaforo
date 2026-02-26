import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Optional

import requests
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel

from config import settings
from hardware import SonoffController
from logic import TrafficLightLogic, TrafficLightColor

# Configuração de Logs
logging_config = {
    "level": logging.INFO,
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
}
logging.basicConfig(**logging_config)
logger = logging.getLogger("TrafficLightApp")

# Inicializa Hardware
controller = SonoffController()

class UpdateData(BaseModel):
    valor_realizado: float
    valor_meta: float

class GlobalState:
    last_realizado: float = 0.0
    last_meta: float = 0.0
    current_color: str = "OFF"
    last_updated: str = "Never"
    error: Optional[str] = None

app_state = GlobalState()

async def fetch_job():
    """Tarefa periódica de busca de dados e atualização do semáforo."""
    logger.info("Iniciando ciclo de verificação de metas...")
    try:
        # Mock de dados se a URL conter 'mock' ou se a requisição falhar
        if "mock" in settings.API_METAS_URL:
            # Simulação simples
            # Em produção, usaria requests.get(settings.API_METAS_URL)
            import random
            realizado = random.uniform(50, 110)
            meta = 100
            logger.info(f"Usando dados MOCK: Realizado={realizado:.2f}, Meta={meta}")
        else:
            response = requests.get(settings.API_METAS_URL, timeout=settings.API_METAS_TIMEOUT)
            response.raise_for_status()
            data = response.json()
            # Ajuste as chaves conforme o JSON real da sua API
            realizado = float(data.get("valor_realizado", 0))
            meta = float(data.get("valor_meta", 0))
            logger.info(f"Dados recebidos API: Realizado={realizado}, Meta={meta}")

        # Atualiza Estado
        app_state.last_realizado = realizado
        app_state.last_meta = meta
        app_state.error = None

        # Lógica
        color = TrafficLightLogic.calculate_state(realizado, meta)
        
        # Hardware
        if color.value != app_state.current_color:
            controller.set_color(color)
            app_state.current_color = color.value
            logger.info(f"COR ATUALIZADA PARA: {color.value}")
        else:
            logger.info(f"Cor mantida: {color.value}")
            
        app_state.last_updated = str(asyncio.get_event_loop().time()) # Timestamp simples

    except Exception as e:
        logger.error(f"Erro no ciclo de atualização: {e}")
        app_state.error = str(e)
        app_state.current_color = TrafficLightColor.ERROR.value
        # Em caso de falha na API, acender luz de erro (Vermelho)
        controller.set_color(TrafficLightColor.ERROR)

async def scheduler_loop():
    """Loop infinito que roda a cada 10 minutos (600s)."""
    while True:
        await fetch_job()
        await asyncio.sleep(600) # 10 minutos

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Inicia o loop em background
    asyncio.create_task(scheduler_loop())
    yield
    # Shutdown: Opcionalmente desligar luzes ao encerrar app
    logger.info("Encerrando aplicação...")
    controller.set_color(TrafficLightColor.OFF)

app = FastAPI(title="API Semáforo IoT", description="Controle de Totem TD 50 via Sonoff", lifespan=lifespan)

@app.get("/")
def read_root():
    return {
        "status": "Online",
        "current_color": app_state.current_color,
        "last_realizado": app_state.last_realizado,
        "last_meta": app_state.last_meta,
        "error": app_state.error
    }

@app.post("/trigger-update")
async def trigger_update(background_tasks: BackgroundTasks):
    """Permite forçar uma atualização manual."""
    background_tasks.add_task(fetch_job)
    return {"message": "Atualização solicitada em background"}

@app.post("/api/v1/data")
async def receive_data(data: UpdateData):
    """
    Recebe dados manualmente (ex: via VBA Excel) e atualiza o semáforo.
    """
    try:
        logger.info(f"Dados manuais recebidos: {data}")
        
        # Atualiza Estado Global
        app_state.last_realizado = data.valor_realizado
        app_state.last_meta = data.valor_meta
        app_state.error = None
        app_state.last_updated = str(asyncio.get_event_loop().time())

        # Recalcula e Atualiza Hardware Imediatamente
        color = TrafficLightLogic.calculate_state(data.valor_realizado, data.valor_meta)
        
        if color.value != app_state.current_color:
            controller.set_color(color)
            app_state.current_color = color.value
            logger.info(f"COR (Manual) ATUALIZADA PARA: {color.value}")
        else:
            logger.info(f"Cor (Manual) mantida: {color.value}")
            
        return {
            "status": "success",
            "current_color": color.value,
            "message": "Dados processados com sucesso"
        }

    except Exception as e:
        logger.error(f"Erro ao processar dados manuais: {e}")
        app_state.error = str(e)
        raise HTTPException(status_code=500, detail=str(e))
