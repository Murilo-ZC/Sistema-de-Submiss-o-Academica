"""
Service Worker - Faz o polling da fila e orquestra o processamento

Responsabilidade: ficar consultando a fila, pegar jobs, chamar o Service B,
reportar resultado de volta à fila. Mostra a necessidade de alguém realizando
essas chamadas entre fila e processador.
"""
import time

import httpx

SERVICE_FILA_URL = "http://localhost:8002"
SERVICE_B_URL = "http://localhost:8001"
POLL_INTERVAL = 1.0


def main() -> None:
    while True:
        try:
            with httpx.Client(timeout=5.0) as client:
                response = client.get(f"{SERVICE_FILA_URL}/jobs/claim")

                if response.status_code == 204:
                    time.sleep(POLL_INTERVAL)
                elif response.status_code == 200:
                    job = response.json()
                    job_id = job["job_id"]
                    text = job["text"]

                    try:
                        resp_b = client.post(
                            f"{SERVICE_B_URL}/uppercase",
                            json={"text": text},
                            timeout=15.0,
                        )
                        resp_b.raise_for_status()
                        data = resp_b.json()

                        client.post(
                            f"{SERVICE_FILA_URL}/jobs/{job_id}/complete",
                            json=data,
                        )
                    except Exception as e:
                        client.post(
                            f"{SERVICE_FILA_URL}/jobs/{job_id}/fail",
                            json={"error": str(e)},
                        )
                else:
                    time.sleep(POLL_INTERVAL)

        except httpx.ConnectError:
            time.sleep(POLL_INTERVAL)
        except Exception:
            time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()
