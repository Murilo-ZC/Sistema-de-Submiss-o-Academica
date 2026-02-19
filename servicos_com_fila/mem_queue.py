"""
Fila em memória - Implementação didática

Este módulo implementa uma fila simples em memória para demonstrar:
1. Desacoplamento entre quem enfileira (API) e quem processa (worker)
2. Armazenamento de jobs com estado (PENDING -> PROCESSING -> COMPLETED/FAILED)
3. Base para o conceito de polling: o worker "consulta" a fila periodicamente
"""
from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import Any
import threading
import uuid


class JobStatus(str, Enum):
    """Estados possíveis de um job na fila."""
    PENDING = "pending"      # Na fila, aguardando processamento
    PROCESSING = "processing"  # Sendo processado pelo worker
    COMPLETED = "completed"   # Processado com sucesso
    FAILED = "failed"        # Falhou no processamento


@dataclass
class Job:
    """Representa um job na fila."""
    id: str
    text: str
    status: JobStatus = JobStatus.PENDING
    result: dict[str, Any] | None = None
    error: str | None = None


class InMemoryQueue:
    """
    Fila em memória thread-safe.

    O worker faz POLLING: periodicamente chama get_pending_job() para
    verificar se há trabalho disponível. Quando não há jobs, retorna None.
    """

    def __init__(self) -> None:
        self._queue: deque[Job] = deque()
        self._jobs: dict[str, Job] = {}
        self._lock = threading.Lock()

    def enqueue(self, text: str) -> Job:
        """Enfileira um novo job e retorna a referência."""
        job = Job(id=str(uuid.uuid4())[:8], text=text)
        with self._lock:
            self._queue.append(job)
            self._jobs[job.id] = job
        return job

    def get_pending_job(self) -> Job | None:
        """
        POLLING: O worker chama este método periodicamente.
        Retorna o próximo job pendente ou None se a fila estiver vazia.
        """
        with self._lock:
            if not self._queue:
                return None
            job = self._queue.popleft()
            job.status = JobStatus.PROCESSING
            return job

    def complete_job(self, job_id: str, result: dict[str, Any]) -> None:
        """Marca o job como concluído com o resultado."""
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id].status = JobStatus.COMPLETED
                self._jobs[job_id].result = result

    def fail_job(self, job_id: str, error: str) -> None:
        """Marca o job como falho."""
        with self._lock:
            if job_id in self._jobs:
                self._jobs[job_id].status = JobStatus.FAILED
                self._jobs[job_id].error = error

    def get_job(self, job_id: str) -> Job | None:
        """Retorna o job pelo ID (usado pelo cliente para POLLING do resultado)."""
        with self._lock:
            return self._jobs.get(job_id)

    @property
    def size(self) -> int:
        """Tamanho atual da fila (jobs aguardando)."""
        with self._lock:
            return len(self._queue)


# Instância global da fila (compartilhada entre API e worker)
queue = InMemoryQueue()
