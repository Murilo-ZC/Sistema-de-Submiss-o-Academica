"""
Service B: Uppercase Processor

Processa o texto recebido convertendo para maiúsculas.
Simula um processamento de 3 segundos.
"""
import asyncio

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Service B - Uppercase Processor")


class TextInput(BaseModel):
    text: str


class TextOutput(BaseModel):
    text: str
    original_length: int
    processed_length: int


@app.post("/uppercase", response_model=TextOutput)
async def uppercase(text_input: TextInput) -> TextOutput:
    """
    Recebe texto e retorna em maiúsculas após 3 segundos de "processamento".
    """
    await asyncio.sleep(3)  # Simula 3 segundos de processamento

    original = text_input.text
    processed = original.upper()

    return TextOutput(
        text=processed,
        original_length=len(original),
        processed_length=len(processed),
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)
