"""
Service A - Recebe requisição e coloca na fila

Responsabilidade: receber a requisição do cliente e enfileirar no Service Fila.
Só isso. Não processa, não tem lógica de fila.
"""
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Service A")

SERVICE_FILA_URL = "http://localhost:8002"


class TransformInput(BaseModel):
    text: str


class TransformSubmitted(BaseModel):
    job_id: str
    message: str = "Job enfileirado. Use GET /result/{job_id} para obter o resultado (polling)."


class TransformResult(BaseModel):
    job_id: str
    status: str
    text: str | None = None
    original_length: int | None = None
    processed_length: int | None = None
    error: str | None = None


@app.post("/transform", response_model=TransformSubmitted)
async def transform(transform_input: TransformInput) -> TransformSubmitted:
    """Recebe o texto e coloca no Service Fila. Retorna job_id."""
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.post(
            f"{SERVICE_FILA_URL}/jobs",
            json={"text": transform_input.text},
        )
        response.raise_for_status()
        data = response.json()
        return TransformSubmitted(job_id=data["job_id"])


@app.get("/result/{job_id}", response_model=TransformResult)
async def get_result(job_id: str) -> TransformResult:
    """Consulta o resultado no Service Fila."""
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.get(f"{SERVICE_FILA_URL}/jobs/{job_id}")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Job não encontrado")
        response.raise_for_status()
        data = response.json()
        return TransformResult(
            job_id=data["job_id"],
            status=data["status"],
            text=data.get("text"),
            original_length=data.get("original_length"),
            processed_length=data.get("processed_length"),
            error=data.get("error"),
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
