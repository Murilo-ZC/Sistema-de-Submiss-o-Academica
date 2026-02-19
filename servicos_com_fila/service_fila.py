"""
Service Fila - Serviço exclusivo da fila em memória

Responsabilidade: apenas a função de fila.
- Enfileira jobs
- Permite "claim" (pegar próximo job)
- Registra completo/falha
- Consulta status de um job
"""
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from starlette.status import HTTP_204_NO_CONTENT

from mem_queue import queue, JobStatus

app = FastAPI(title="Service Fila")


class EnqueueInput(BaseModel):
    text: str


class EnqueueOutput(BaseModel):
    job_id: str


class JobClaimed(BaseModel):
    job_id: str
    text: str


class JobCompleteInput(BaseModel):
    text: str
    original_length: int
    processed_length: int


class JobFailInput(BaseModel):
    error: str


class JobResult(BaseModel):
    job_id: str
    status: str
    text: str | None = None
    original_length: int | None = None
    processed_length: int | None = None
    error: str | None = None


@app.post("/jobs", response_model=EnqueueOutput)
async def enqueue(data: EnqueueInput) -> EnqueueOutput:
    """Enfileira um novo job."""
    job = queue.enqueue(data.text)
    return EnqueueOutput(job_id=job.id)


@app.get("/jobs/claim", response_model=JobClaimed | None)
async def claim() -> JobClaimed | Response:
    """Retorna o próximo job pendente. 204 se a fila estiver vazia."""
    job = queue.get_pending_job()
    if job is None:
        return Response(status_code=HTTP_204_NO_CONTENT)
    return JobClaimed(job_id=job.id, text=job.text)


@app.post("/jobs/{job_id}/complete")
async def complete(job_id: str, data: JobCompleteInput) -> dict:
    """Marca o job como concluído."""
    queue.complete_job(job_id, data.model_dump())
    return {"status": "ok"}


@app.post("/jobs/{job_id}/fail")
async def fail(job_id: str, data: JobFailInput) -> dict:
    """Marca o job como falho."""
    queue.fail_job(job_id, data.error)
    return {"status": "ok"}


@app.get("/jobs/{job_id}", response_model=JobResult)
async def get_job(job_id: str) -> JobResult:
    """Retorna o status e resultado de um job."""
    job = queue.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job não encontrado")

    result = JobResult(
        job_id=job.id,
        status=job.status.value,
        error=job.error,
    )
    if job.status == JobStatus.COMPLETED and job.result:
        result.text = job.result.get("text")
        result.original_length = job.result.get("original_length")
        result.processed_length = job.result.get("processed_length")

    return result


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8002)
