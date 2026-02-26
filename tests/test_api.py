import logging
import time
import requests
import subprocess
import sys
import os
import signal

# Configurações
BASE_URL = "http://127.0.0.1:8000"
API_URL = f"{BASE_URL}/api/v1/data"

def wait_for_server(url, timeout=10):
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return True
        except requests.ConnectionError:
            time.sleep(0.5)
    return False

def run_tests():
    print("Iniciando servidor uvicorn...")
    # Inicia o servidor em background
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=os.getcwd(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    try:
        if not wait_for_server(BASE_URL):
            print("Erro: Servidor nao iniciou a tempo.")
            return

        print("Servidor online. Executando testes...")

        # Teste 1: Verde
        payload = {"valor_realizado": 100.0, "valor_meta": 100.0}
        response = requests.post(API_URL, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["current_color"] == "verde"
        print("TEST GREEN: PASS")

        # Teste 2: Amarelo
        payload = {"valor_realizado": 80.0, "valor_meta": 100.0}
        response = requests.post(API_URL, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["current_color"] == "amarelo"
        print("TEST YELLOW: PASS")

        # Teste 3: Vermelho
        payload = {"valor_realizado": 50.0, "valor_meta": 100.0}
        response = requests.post(API_URL, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["current_color"] == "vermelho"
        print("TEST RED: PASS")
        
        print("\nTODOS OS TESTES PASSARAM COM SUCESSO!")

    except AssertionError as e:
        print(f"\nFALHA NO TESTE: {e}")
    except Exception as e:
        print(f"\nERRO: {e}")
    finally:
        print("Encerrando servidor...")
        process.terminate()
        process.wait()

if __name__ == "__main__":
    run_tests()
