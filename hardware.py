import logging
import requests
import time
from config import settings
from logic import TrafficLightColor

# Configuração de Logs
logger = logging.getLogger(__name__)

class SonoffController:
    def __init__(self):
        self.mode = settings.SONOFF_MODE
        self.tasmota_url = settings.SONOFF_TASMOTA_URL
        # Mapeamento Cor -> Canal
        self.channel_map = {
            TrafficLightColor.GREEN: settings.RELAY_CHANNEL_GREEN,
            TrafficLightColor.YELLOW: settings.RELAY_CHANNEL_YELLOW,
            TrafficLightColor.RED: settings.RELAY_CHANNEL_RED
        }

    def set_color(self, color: TrafficLightColor):
        """
        Ativa a cor desejada e desativa as outras.
        Garante exclusividade mútua.
        """
        logging.info(f"Alterando semáforo para: {color.value}")

        if color == TrafficLightColor.ERROR:
             # Em caso de erro, por enquanto vamos acender o vermelho fixo
             # Melhoria futura: implementar piscar (blink)
             self._activate_channel(self.channel_map[TrafficLightColor.RED])
             return

        if color == TrafficLightColor.OFF:
            self._turn_off_all()
            return

        target_channel = self.channel_map.get(color)
        if target_channel:
            self._activate_channel(target_channel)

    def _turn_off_all(self):
        """Desliga todos os canais conhecidos."""
        # Assume que são 3 canais principais.
        # Envia comando para desligar todos.
        # Otimização: Se usar POWER0 enviaria para todos no Tasmota? Depende da config.
        # Vamos iterar para garantir.
        for channel in [settings.RELAY_CHANNEL_GREEN, settings.RELAY_CHANNEL_YELLOW, settings.RELAY_CHANNEL_RED]:
            self._send_power_command(channel, False)

    def _activate_channel(self, channel: int):
        """Lula um canal específico e desliga os outros."""
        # Primeiro desliga os outros para evitar sobreposição de carga?
        # Ou liga o novo e desliga os velhos? Para semáforo, melhor desligar tudo depois ligar o certo,
        # ou desligar os outros. Vamos desligar todos que não sejam o alvo.
        
        all_channels = [settings.RELAY_CHANNEL_GREEN, settings.RELAY_CHANNEL_YELLOW, settings.RELAY_CHANNEL_RED]
        
        # Estratégia: Desligar os que estão ligados DIFERENTES do alvo
        # Para simplificar e garantir segurança: Desliga TODOS, depois liga o ALVO.
        # Pode haver um 'blink' rápido de escuro, mas é mais seguro eletricamente.
        
        for c in all_channels:
             if c != channel:
                 self._send_power_command(c, False)
        
        # Agora liga o alvo
        self._send_power_command(channel, True)

    def _send_power_command(self, channel: int, state: bool):
        state_str = "ON" if state else "OFF"
        
        if self.mode == "HTTP":
            # Tasmota API: http://<ip>/cm?cmnd=Power<N>%20<On|Off>
            command = f"Power{channel} {state_str}"
            url = f"{self.tasmota_url}/cm"
            try:
                response = requests.get(url, params={"cmnd": command}, timeout=2)
                if response.status_code == 200:
                    logger.debug(f"Comando enviado com sucesso: {command}")
                else:
                    logger.error(f"Falha ao enviar comando {command}. Status: {response.status_code}")
            except Exception as e:
                logger.error(f"Erro ao comunicar com Sonoff (HTTP): {e}")

        elif self.mode == "LAN":
            # Implementação placeholder para pysonofflan (requer descoberta e envio de bytes)
            # Devido à complexidade de setup sem hardware, vamos logar apenas.
            logger.warning(f"[LAN MODE SIMULADO] Channel {channel} -> {state_str}")
            # Em produção, aqui entraria o código usando pysonofflan.
