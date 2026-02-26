# Sistema de Controle de Semáforo IoT (Metas)

Este projeto implementa um sistema de controle para um totem de semáforo (TD 50) usando um dispositivo Sonoff, baseado no atingimento de metas.

## Estrutura

- **main.py**: Aplicação principal (FastAPI + Background Scheduler).
- **config.py**: Gerenciamento de configurações.
- **hardware.py**: Controlador do Sonoff (HTTP/Tasmota ou LAN).
- **logic.py**: Regras de negócio (Cálculo de cores).

## Pré-requisitos

- Python 3.9+
- Acesso à rede do Sonoff
- Acesso à API de Metas

## Configuração

1. **Instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure o ambiente:**
   - Copie o arquivo de exemplo:
     ```bash
     copy .env.example .env
     ```
   - Edite o arquivo `.env` com os dados da sua rede e API.

3. **Hardware (Sonoff):**
   - **Modo Recomendado (HTTP - Tasmota):** Instale o firmware Tasmota no Sonoff e configure o IP fixo. Preencha `SONOFF_TASMOTA_URL` no .env.
   - **Modo Original (LAN):** Requer `device_id` e `api_key`. O código possui suporte básico via `pysonofflan`.

## Execução

Para iniciar o servidor:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

O sistema iniciará automaticamente o ciclo de verificação a cada 10 minutos.

## Logs

O sistema exibe logs no console indicando:

- Dados recebidos da API (ou Mock).
- Cor calculada.
- Comandos enviados ao Sonoff.
