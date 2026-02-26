import os
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env se existir
load_dotenv()

class Settings:
    # API Metas
    API_METAS_URL = os.getenv("API_METAS_URL", "http://localhost:8000/mock/metas")
    API_METAS_TIMEOUT = int(os.getenv("API_METAS_TIMEOUT_SECONDS", "10"))

    # Sonoff
    SONOFF_MODE = os.getenv("SONOFF_MODE", "HTTP").upper() # HTTP ou LAN
    
    # Configuração LAN
    SONOFF_DEVICE_ID = os.getenv("SONOFF_DEVICE_ID")
    SONOFF_IP_ADDRESS = os.getenv("SONOFF_IP_ADDRESS")
    SONOFF_API_KEY = os.getenv("SONOFF_API_KEY") # Pode ser vazio

    # Configuração HTTP (Tasmota)
    SONOFF_TASMOTA_URL = os.getenv("SONOFF_TASMOTA_URL", "http://192.168.1.100")

    # Mapeamento de Canais
    RELAY_CHANNEL_GREEN = int(os.getenv("RELAY_CHANNEL_GREEN", "1"))
    RELAY_CHANNEL_YELLOW = int(os.getenv("RELAY_CHANNEL_YELLOW", "2"))
    RELAY_CHANNEL_RED = int(os.getenv("RELAY_CHANNEL_RED", "3"))

    # Limites
    THRESHOLD_GREEN_PERCENT = float(os.getenv("THRESHOLD_GREEN_PERCENT", "95.0"))
    THRESHOLD_YELLOW_MIN_PERCENT = float(os.getenv("THRESHOLD_YELLOW_MIN_PERCENT", "70.0"))

settings = Settings()
