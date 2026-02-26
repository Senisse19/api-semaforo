import time
import logging
from hardware import SonoffController
from logic import TrafficLightColor

# Configuração de Logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger("WiringTest")

def test_cycle():
    logger.info("INICIANDO TESTE DE FIAÇÃO (WIRING TEST)")
    logger.info("As luzes devem acender na sequência: VERDE -> AMARELO -> VERMELHO -> DESLIGADO")
    logger.info("Pressione CTRL+C para encerrar.")

    controller = SonoffController()

    try:
        while True:
            # VERDE
            logger.info(">>> TESTANDO VEERDE (GREEN)")
            controller.set_color(TrafficLightColor.GREEN)
            time.sleep(3)

            # AMARELO
            logger.info(">>> TESTANDO AMARELO (YELLOW)")
            controller.set_color(TrafficLightColor.YELLOW)
            time.sleep(3)

            # VERMELHO
            logger.info(">>> TESTANDO VERMELHO (RED)")
            controller.set_color(TrafficLightColor.RED)
            time.sleep(3)

            # OFF
            logger.info(">>> APAGANDO TUDO (OFF)")
            controller.set_color(TrafficLightColor.OFF)
            time.sleep(2)
            
    except KeyboardInterrupt:
        logger.info("Teste encerrado pelo usuário.")
        controller.set_color(TrafficLightColor.OFF)
        logger.info("Luzes apagadas.")

if __name__ == "__main__":
    test_cycle()
