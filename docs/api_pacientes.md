# Documentação da API de Pacientes - E-Digital SaaS

Este documento descreve como utilizar os endpoints da API do módulo de pacientes do sistema E-Digital.

**URL Base da API:** `/api/patients/`

**Autenticação:** Todas as requisições para esta API exigem autenticação via Token JWT (Bearer Token no cabeçalho `Authorization`).

**Multi-Tenancy:** Todas as operações são automaticamente filtradas e associadas à clínica (tenant) do usuário autenticado. Um usuário só pode visualizar e gerenciar pacientes pertencentes à sua própria clínica.

## 1. Pacientes (Patients)

Gerencia os pacientes cadastrados na clínica.

*   **Endpoint Base:** `/api/patients/patients/`

### 1.1. Listar Pacientes

*   **Método:** `GET`
*   **Endpoint:** `/api/patients/patients/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Query Params (Opcional):** Pode suportar filtros por nome, CPF, etc. (Ex: `?search=NomeCompleto` ou `?cpf=12345678900` - *filtros a serem implementados se necessário*).
*   **Resposta de Sucesso (200 OK):** Lista de pacientes da clínica do usuário.
    ```json
    [
        {
            "id": "uuid_paciente_1",
            "full_name": "Maria da Silva",
            "date_of_birth": "1985-03-15",
            "gender": "Feminino",
            "cpf": "111.222.333-44",
            "rg": "12.345.678-9",
            "email": "maria.silva@email.com",
            "phone_number": "(11) 99999-8888",
            "alternative_phone_number": null,
            "address_street": "Rua Exemplo",
            "address_number": "123",
            "address_complement": "Apto 45",
            "address_neighborhood": "Centro",
            "address_city": "Cidade Exemplo",
            "address_state": "SP",
            "address_zip_code": "12345-678",
            "marital_status": "Casada",
            "occupation": "Professora",
            "emergency_contact_name": "João da Silva",
            "emergency_contact_phone": "(11) 98888-7777",
            "insurance_provider": "Saúde Total",
            "insurance_id_number": "987654321",
            "is_active": true,
            "created_at": "...",
            "updated_at": "..."
        },
        // ... outros pacientes
    ]
    ```

### 1.2. Criar Paciente

*   **Método:** `POST`
*   **Endpoint:** `/api/patients/patients/`
*   **Permissões:** Usuário autenticado pertencente a uma clínica.
*   **Corpo da Requisição (JSON):** Dados do paciente (campos obrigatórios como `full_name` e outros conforme definido no modelo/serializer).
    ```json
    {
        "full_name": "Pedro Souza",
        "date_of_birth": "1990-07-20",
        "cpf": "444.555.666-77", // Opcional ou obrigatório dependendo da validação
        "email": "pedro.souza@email.com",
        "phone_number": "(21) 97777-6666",
        // ... outros campos opcionais
        "is_active": true
    }
    ```
*   **Resposta de Sucesso (201 Created):** Detalhes do paciente criado (o campo `tenant` é definido automaticamente).
    ```json
    {
        "id": "uuid_novo_paciente",
        "full_name": "Pedro Souza",
        // ... todos os campos do paciente
    }
    ```
*   **Respostas de Erro:**
    *   `400 Bad Request`: Se dados obrigatórios faltarem ou forem inválidos (ex: CPF duplicado na clínica, se a validação estiver ativa).

### 1.3. Obter Detalhes do Paciente

*   **Método:** `GET`
*   **Endpoint:** `/api/patients/patients/{patient_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica do paciente.
*   **Resposta de Sucesso (200 OK):** Detalhes do paciente especificado.

### 1.4. Atualizar Paciente (Parcial ou Completa)

*   **Método:** `PUT` (Completa) ou `PATCH` (Parcial)
*   **Endpoint:** `/api/patients/patients/{patient_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica do paciente.
*   **Corpo da Requisição (JSON):** Campos a serem atualizados.
*   **Resposta de Sucesso (200 OK):** Detalhes do paciente atualizado.

### 1.5. Deletar Paciente

*   **Método:** `DELETE`
*   **Endpoint:** `/api/patients/patients/{patient_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica do paciente.
*   **Resposta de Sucesso (204 No Content):** Paciente deletado com sucesso.
*   **Observação:** A exclusão pode ser impedida se o paciente tiver relacionamentos protegidos (como agendamentos, definidos com `on_delete=models.PROTECT`).


