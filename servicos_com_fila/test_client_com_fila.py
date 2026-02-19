"""
Cliente de teste - Demonstra o conceito de POLLING

Este script mostra como o cliente:
1. Envia POST /transform e recebe job_id IMEDIATAMENTE (sem esperar os 3s)
2. Faz POLLING em GET /result/{job_id} até o job estar completo
3. Obtém o resultado quando pronto

O polling do cliente é análogo ao polling do worker na fila:
- Worker: consulta a fila a cada N segundos -> "tem job para processar?"
- Cliente: consulta o status a cada N segundos -> "meu job já terminou?"
"""
import time

import httpx

API_URL = "http://localhost:8000"
POLL_INTERVAL = 0.5  # Cliente faz polling a cada 0.5 segundos


def main() -> None:
    print("=" * 60)
    print("Demonstração: Fila em Memória + Polling")
    print("=" * 60)

    # 1. Submete o job (resposta IMEDIATA)
    payload = {"text": "Olá mundo! Este é um teste com fila."}
    print(f"\n1. POST /transform com payload: {payload}")
    print("   (Resposta instantânea - job vai para a fila)\n")

    with httpx.Client(timeout=15.0) as client:
        response = client.post(f"{API_URL}/transform", json=payload)
        response.raise_for_status()
        data = response.json()

    job_id = data["job_id"]
    print(f"   Resposta: {data}")
    print(f"   Job ID: {job_id}")

    # 2. POLLING: Consulta o resultado até estar pronto
    print(f"\n2. POLLING em GET /result/{job_id}")
    print(f"   (Consultando a cada {POLL_INTERVAL}s até completed ou failed)\n")

    poll_count = 0
    with httpx.Client(timeout=15.0) as client:
        while True:
            poll_count += 1
            response = client.get(f"{API_URL}/result/{job_id}")
            response.raise_for_status()
            result = response.json()

            status = result["status"]
            print(f"   Poll #{poll_count}: status = {status}")

            if status == "completed":
                print("\n   ✓ Job concluído!")
                print(f"     Texto processado: {result['text']}")
                print(f"     Tamanho original: {result['original_length']}")
                print(f"     Tamanho processado: {result['processed_length']}")
                break
            elif status == "failed":
                print(f"\n   ✗ Job falhou: {result.get('error', 'Unknown')}")
                break

            # Aguarda antes do próximo poll (conceito de polling)
            time.sleep(POLL_INTERVAL)

    print("\n" + "=" * 60)
    print("Conceito: o cliente NÃO bloqueou esperando os 3 segundos.")
    print("Recebeu job_id na hora e fez polling para obter o resultado.")
    print("=" * 60)


if __name__ == "__main__":
    main()
