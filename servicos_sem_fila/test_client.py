"""
Script de exemplo para testar o fluxo completo como cliente.

Uso:
    1. Em um terminal: python service_b_uppercase.py
    2. Em outro terminal: python service_a_api.py
    3. Neste script: python test_client.py
"""
import httpx


def main():
    url = "http://localhost:8000/transform"
    payload = {"text": "Olá mundo! Este é um teste."}

    print("Enviando POST /transform para Service A...")
    print(f"Payload: {payload}\n")

    with httpx.Client(timeout=15.0) as client:
        response = client.post(url, json=payload)
        response.raise_for_status()
        result = response.json()

    print("Resposta (HTTP 200):")
    print(f"  Texto processado: {result['text']}")
    print(f"  Tamanho original: {result['original_length']}")
    print(f"  Tamanho processado: {result['processed_length']}")


if __name__ == "__main__":
    main()
