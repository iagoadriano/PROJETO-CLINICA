# Documentação da API de Agendamento - E-Digital SaaS

Este documento descreve como utilizar os endpoints da API do módulo de agendamento do sistema E-Digital.

**URL Base da API:** `/api/scheduling/`

**Autenticação:** Todas as requisições para esta API exigem autenticação via Token JWT (Bearer Token no cabeçalho `Authorization`).

**Multi-Tenancy:** Todas as operações são automaticamente filtradas e associadas à clínica (tenant) do usuário autenticado. Um usuário só pode visualizar e gerenciar dados pertencentes à sua própria clínica.

## 1. Salas (Rooms)

Gerencia as salas disponíveis na clínica.

*   **Endpoint Base:** `/api/scheduling/rooms/`

### 1.1. Listar Salas

*   **Método:** `GET`
*   **Endpoint:** `/api/scheduling/rooms/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Resposta de Sucesso (200 OK):** Lista de salas da clínica do usuário.
    ```json
    [
        {
            "id": "uuid_da_sala_1",
            "name": "Sala de Terapia 1",
            "description": "Sala no primeiro andar",
            "is_active": true
        },
        {
            "id": "uuid_da_sala_2",
            "name": "Consultório Psiquiatria",
            "description": null,
            "is_active": true
        }
    ]
    ```

### 1.2. Criar Sala

*   **Método:** `POST`
*   **Endpoint:** `/api/scheduling/rooms/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "name": "Nova Sala de Reunião",
        "description": "Sala com projetor",
        "is_active": true 
    }
    ```
*   **Resposta de Sucesso (201 Created):** Detalhes da sala criada (o campo `tenant` é definido automaticamente).
    ```json
    {
        "id": "uuid_da_nova_sala",
        "name": "Nova Sala de Reunião",
        "description": "Sala com projetor",
        "is_active": true
    }
    ```
*   **Respostas de Erro:**
    *   `400 Bad Request`: Se o nome da sala já existir na clínica.

### 1.3. Obter Detalhes da Sala

*   **Método:** `GET`
*   **Endpoint:** `/api/scheduling/rooms/{room_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica da sala.
*   **Resposta de Sucesso (200 OK):** Detalhes da sala especificada.

### 1.4. Atualizar Sala (Parcial ou Completa)

*   **Método:** `PUT` (Completa) ou `PATCH` (Parcial)
*   **Endpoint:** `/api/scheduling/rooms/{room_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica da sala.
*   **Corpo da Requisição (JSON):** Campos a serem atualizados.
*   **Resposta de Sucesso (200 OK):** Detalhes da sala atualizada.

### 1.5. Deletar Sala

*   **Método:** `DELETE`
*   **Endpoint:** `/api/scheduling/rooms/{room_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica da sala.
*   **Resposta de Sucesso (204 No Content):** Sala deletada com sucesso.

---

## 2. Disponibilidade do Profissional (Professional Availability)

Gerencia os horários em que os profissionais estão disponíveis para atendimento.

*   **Endpoint Base:** `/api/scheduling/availability/`

### 2.1. Listar Disponibilidades

*   **Método:** `GET`
*   **Endpoint:** `/api/scheduling/availability/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Query Params (Opcional):** `professional={user_id}` para filtrar por profissional.
*   **Resposta de Sucesso (200 OK):** Lista de disponibilidades da clínica (ou do profissional filtrado).
    ```json
    [
        {
            "id": "uuid_disp_1",
            "professional": "uuid_profissional_1",
            "professional_details": { ...dados do usuário profissional... },
            "start_time": "2025-06-10T09:00:00Z",
            "end_time": "2025-06-10T12:00:00Z"
        }
    ]
    ```

### 2.2. Criar Disponibilidade

*   **Método:** `POST`
*   **Endpoint:** `/api/scheduling/availability/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "professional": "uuid_do_profissional_da_clinica",
        "start_time": "2025-06-11T14:00:00Z",
        "end_time": "2025-06-11T18:00:00Z"
    }
    ```
*   **Resposta de Sucesso (201 Created):** Detalhes da disponibilidade criada.
*   **Respostas de Erro:**
    *   `400 Bad Request`: Se o profissional não pertence à clínica, se o horário conflita com outra disponibilidade do mesmo profissional, ou se `end_time` <= `start_time`.

### 2.3. Obter, Atualizar, Deletar Disponibilidade

*   **Métodos:** `GET`, `PUT`, `PATCH`, `DELETE`
*   **Endpoint:** `/api/scheduling/availability/{availability_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica da disponibilidade.
*   **Funcionamento:** Similar aos endpoints de Salas.

---

## 3. Agendamentos (Appointments)

Gerencia os agendamentos de consultas.

*   **Endpoint Base:** `/api/scheduling/appointments/`

### 3.1. Listar Agendamentos

*   **Método:** `GET`
*   **Endpoint:** `/api/scheduling/appointments/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Query Params (Opcional):** `professional={user_id}`, `patient={user_id}`, `room={room_id}`, `status={status_choice}`, `start_time__gte={datetime}`, `end_time__lte={datetime}` etc. (filtros podem ser adicionados via `django-filter`).
*   **Resposta de Sucesso (200 OK):** Lista de agendamentos da clínica (ou filtrados).
    ```json
    [
        {
            "id": "uuid_agendamento_1",
            "professional": "uuid_profissional_1",
            "professional_details": { ... },
            "patient": "uuid_paciente_1",
            "patient_details": { ... },
            "room": "uuid_sala_1",
            "room_details": { ... },
            "start_time": "2025-06-12T10:00:00Z",
            "end_time": "2025-06-12T11:00:00Z",
            "status": "scheduled",
            "notes": "Primeira consulta.",
            "created_at": "...",
            "updated_at": "..."
        }
    ]
    ```

### 3.2. Criar Agendamento

*   **Método:** `POST`
*   **Endpoint:** `/api/scheduling/appointments/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "professional": "uuid_profissional_da_clinica",
        "patient": "uuid_paciente_da_clinica",
        "room": "uuid_sala_da_clinica",
        "start_time": "2025-06-13T15:00:00Z",
        "end_time": "2025-06-13T16:00:00Z",
        "status": "scheduled", // Opcional, default é scheduled
        "notes": "Consulta de rotina" // Opcional
    }
    ```
*   **Resposta de Sucesso (201 Created):** Detalhes do agendamento criado.
*   **Respostas de Erro:**
    *   `400 Bad Request`: Se profissional, paciente ou sala não pertencem à clínica; se `end_time` <= `start_time`; se houver conflito de horário para o profissional ou para a sala.

### 3.3. Obter, Atualizar, Deletar Agendamento

*   **Métodos:** `GET`, `PUT`, `PATCH`, `DELETE`
*   **Endpoint:** `/api/scheduling/appointments/{appointment_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica do agendamento.
*   **Funcionamento:** Similar aos endpoints de Salas. Ao atualizar (`PUT`/`PATCH`), as validações de conflito são reexecutadas.


