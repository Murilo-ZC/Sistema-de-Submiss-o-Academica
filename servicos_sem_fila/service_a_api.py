"""
Service A: FastAPI API Principal

Recebe requisições do cliente e delega o processamento ao Service B.
"""
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Service A - API Principal")

# URL interna do Service B (ajuste se necessário)
SERVICE_B_URL = "http://localhost:8001"


class TransformInput(BaseModel):
    text: str


class TransformOutput(BaseModel):
    text: str
    original_length: int
    processed_length: int


@app.post("/transform", response_model=TransformOutput)
async def transform(transform_input: TransformInput) -> TransformOutput:
    """
    Recebe texto do cliente, encaminha para o Service B (/uppercase)
    e retorna o resultado processado.
    """
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                f"{SERVICE_B_URL}/uppercase",
                json={"text": transform_input.text},
            )
            response.raise_for_status()
            data = response.json()
            return TransformOutput(
                text=data["text"],
                original_length=data["original_length"],
                processed_length=data["processed_length"],
            )
        except httpx.ConnectError:
            raise HTTPException(
                status_code=503,
                detail="Service B (Uppercase Processor) não está disponível. "
                "Certifique-se de que está rodando na porta 8001.",
            )
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"Erro ao processar no Service B: {e.response.text}",
            )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
