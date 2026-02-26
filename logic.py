from enum import Enum
from config import settings

class TrafficLightColor(Enum):
    GREEN = "verde"
    YELLOW = "amarelo"
    RED = "vermelho"
    OFF = "desligado"
    ERROR = "erro" # Vermelho piscante ou estado de alerta

class TrafficLightLogic:
    @staticmethod
    def calculate_state(realizado: float, meta: float) -> TrafficLightColor:
        """
        Calcula a cor do semáforo baseada no percentual de atingimento da meta.
        
        Regras:
        VERDE: Percentual >= 95%
        AMARELA: 70% <= Percentual < 95%
        VERMELHA: Percentual < 70%
        """
        if meta == 0:
            # Evita divisão por zero. Se meta é 0 e realizado > 0, superou? Ou erro?
            # Assumindo erro ou tratamento específico. Por segurança: Vermelho ou Amarelo?
            # Se a meta é 0, tecnicamente qualquer valor é infinito %. Vamos retornar Vermelho por segurança de dados.
            return TrafficLightColor.RED
        
        percentual = (realizado / meta) * 100.0

        if percentual >= settings.THRESHOLD_GREEN_PERCENT:
            return TrafficLightColor.GREEN
        elif percentual >= settings.THRESHOLD_YELLOW_MIN_PERCENT:
            return TrafficLightColor.YELLOW
        else:
            return TrafficLightColor.RED
