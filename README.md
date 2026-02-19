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
   python servicos_sem_fila/service_b_uppercase.py
   ```

3. **Iniciar o Service A (em outro terminal):**
   ```bash
   python servicos_sem_fila/service_a_api.py
   ```

4. **Testar:**
   ```bash
   python servicos_sem_fila/test_client.py
   ```
   
   Ou via curl:
   ```bash
   curl -X POST http://localhost:8000/transform \
     -H "Content-Type: application/json" \
     -d '{"text": "Olá mundo!"}'
   ```

### Arquivos

- `servicos_sem_fila/service_a_api.py` - API principal com endpoint `POST /transform`
- `servicos_sem_fila/service_b_uppercase.py` - Processador com endpoint `POST /uppercase`
- `servicos_sem_fila/test_client.py` - Cliente de teste

---

## Exemplo: Com Fila em Memória + Polling

Cada serviço tem uma responsabilidade única. Facilita acompanhar a linha de evolução
das chamadas e ver a necessidade de alguém (o Worker) realizar a orquestração.

### Arquitetura

```
[Cliente]
   | POST /transform
   v
[Service A] (8000) ── POST /jobs ──> [Service Fila] (8002)
   | Só recebe e delega                 Só função de fila
   |                                           |
   | GET /result/{id} <────────────────────────┤
   | (repassa da Fila)                          │
   |                                    GET /jobs/claim (polling)
   |                                            │
   |                                    [Service Worker]
   |                                            │ POST /uppercase
   |                                            v
   |                                    [Service B] (8001)
   |                                            Só converte em 3s
   |                                            │
   |                                    POST /jobs/{id}/complete
   |                                            └─────────────────> [Service Fila]
```

### Responsabilidades

- **Service A**: Recebe requisição, coloca na fila, repassa resultado.
- **Service B**: Converte texto em maiúsculas (3s).
- **Service Fila**: Função de fila somente (enqueue, claim, complete, fail).
- **Service Worker**: Faz o polling na fila, chama B, reporta à fila.

### Como executar

1. **Instalar dependências:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Iniciar o Service B (terminal 1):**
   ```bash
   python servicos_sem_fila/service_b_uppercase.py
   ```

3. **Iniciar o Service Fila (terminal 2):**
   ```bash
   cd servicos_com_fila && python service_fila.py
   ```

4. **Iniciar o Service A (terminal 3):**
   ```bash
   cd servicos_com_fila && python service_a_com_fila.py
   ```

5. **Iniciar o Service Worker (terminal 4):**
   ```bash
   cd servicos_com_fila && python service_worker.py
   ```

6. **Testar:**
   ```bash
   python servicos_com_fila/test_client_com_fila.py
   ```

### Arquivos

- `servicos_com_fila/mem_queue.py` - Lógica da fila em memória
- `servicos_com_fila/service_fila.py` - **Service Fila** (só fila)
- `servicos_com_fila/service_a_com_fila.py` - **Service A** (recebe e delega)
- `servicos_com_fila/service_worker.py` - **Service Worker** (polling e orquestração)
- `servicos_com_fila/test_client_com_fila.py` - Cliente de teste
- `servicos_com_fila/test_fila_multiplos_jobs.py` - Demonstra vários jobs na fila