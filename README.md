# Sistema-de-Submiss-o-Academica
Repositório criado para demonstrar as etapas do processo de adicionar uma fila ao projeto. Também é objetivo do projeto estudar decisões arquiteturais e seus impactos no desenvolvimento da solução.

## 02 - Fila em memória

Aqui vamos fazer uma adição da fila em memória e utilizar ela para estudar como essa estrutura pode ser utilizada no desenvolvimento dos projetos.

Cada um dos detalhes será implementado em uma branch diferente, para facilitar o acompanhamento e a evolução do projeto.

---

## Exemplo: Serviços FastAPI (Service A + Service B)

Arquitetura de dois serviços comunicando via HTTP:

```
[Cliente]
   |
   | HTTP POST /transform
   v
[Service A: FastAPI API] (porta 8000)
   |
   | HTTP POST /uppercase (interno)
   v
[Service B: Uppercase Processor] (porta 8001)
   |
   | (3s de processamento)
   v
[Service A] -> HTTP 200 -> [Cliente]
```

### Como executar

1. **Instalar dependências:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Iniciar o Service B (em um terminal):**
   ```bash
   python service_b_uppercase.py
   ```

3. **Iniciar o Service A (em outro terminal):**
   ```bash
   python service_a_api.py
   ```

4. **Testar:**
   ```bash
   python test_client.py
   ```
   
   Ou via curl:
   ```bash
   curl -X POST http://localhost:8000/transform \
     -H "Content-Type: application/json" \
     -d '{"text": "Olá mundo!"}'
   ```

### Arquivos

- `service_a_api.py` - API principal com endpoint `POST /transform`
- `service_b_uppercase.py` - Processador com endpoint `POST /uppercase`
- `test_client.py` - Cliente de teste