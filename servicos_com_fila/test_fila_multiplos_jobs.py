"""
Demonstra a fila com MÚLTIPLOS jobs.

Envia 3 jobs em sequência rápida (sem esperar resultado).
A fila acumula os 3 jobs e o worker processa um por um (~3s cada).
Mostra como o sistema trabalha "com mais um elemento" (a fila).
"""
import threading
import time

import httpx

API_URL = "http://localhost:8000"
POLL_INTERVAL = 0.3


def poll_until_done(client: httpx.Client, job_id: str) -> dict:
    """Faz polling até o job estar completo."""
    while True:
        response = client.get(f"{API_URL}/result/{job_id}")
        response.raise_for_status()
        result = response.json()
        if result["status"] in ("completed", "failed"):
            return result
        time.sleep(POLL_INTERVAL)


def main() -> None:
    print("=" * 60)
    print("Demonstração: Fila com múltiplos jobs")
    print("=" * 60)
    print("\nEnviando 3 jobs em sequência rápida (sem esperar)...")
    print("Cada um leva ~3s no Service B. A fila os processa em ordem.\n")

    with httpx.Client(timeout=30.0) as client:
        # Enfileira 3 jobs rapidamente
        jobs = []
        for i, text in enumerate(["Primeiro", "Segundo", "Terceiro"], 1):
            response = client.post(f"{API_URL}/transform", json={"text": text})
            response.raise_for_status()
            data = response.json()
            jobs.append((data["job_id"], f"Job {i}"))
            print(f"  ✓ {data['job_id']} enfileirado: '{text}'")

        print("\nTodos na fila! Worker processando um por um...\n")

        # Polling de cada job (em paralelo para não bloquear)
        results = {}
        def fetch_result(job_id: str, label: str) -> None:
            r = poll_until_done(client, job_id)
            results[job_id] = (label, r)

        threads = [
            threading.Thread(target=fetch_result, args=(job_id, label))
            for job_id, label in jobs
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Exibe resultados na ordem
        print("Resultados:")
        for job_id, label in jobs:
            _, r = results[job_id]
            status = r["status"]
            text = r.get("text", r.get("error", "?"))
            print(f"  {label} ({job_id}): {status} -> {text}")

    print("\n" + "=" * 60)
    print("Observação: os 3 jobs ficaram na fila e foram processados")
    print("em sequência pelo worker (um de cada vez, ~3s cada).")
    print("=" * 60)


if __name__ == "__main__":
    main()
