# Documentação da API do Prontuário Eletrônico (PEP) - E-Digital SaaS

Este documento descreve como utilizar os endpoints da API do módulo de Prontuário Eletrônico (PEP) do sistema E-Digital, começando pelas Notas Clínicas/Evoluções.

**Autenticação:** Todas as requisições para esta API exigem autenticação via Token JWT (Bearer Token no cabeçalho `Authorization`).

**Multi-Tenancy:** Todas as operações são automaticamente filtradas e associadas à clínica (tenant) do usuário autenticado. Um usuário só pode visualizar e gerenciar dados pertencentes à sua própria clínica.

## 1. Notas Clínicas / Evoluções (Clinical Notes)

Gerencia as notas clínicas (evoluções, anamneses parciais, etc.) associadas a um paciente específico.

**Estrutura da URL:** As notas clínicas são acessadas como um recurso aninhado sob o paciente correspondente.

*   **Endpoint Base Aninhado:** `/api/patients/{patient_id}/notes/`
    *   `{patient_id}`: O UUID do paciente ao qual as notas pertencem.

### 1.1. Listar Notas Clínicas de um Paciente

*   **Método:** `GET`
*   **Endpoint:** `/api/patients/{patient_id}/notes/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica do paciente.
*   **Resposta de Sucesso (200 OK):** Lista de notas clínicas do paciente especificado, ordenadas da mais recente para a mais antiga.
    ```json
    [
        {
            "id": "uuid_nota_2",
            "patient": "uuid_paciente_1",
            "patient_details": { ... dados do paciente ... },
            "author": "uuid_profissional_1",
            "author_details": { ... dados do profissional autor ... },
            "note_type": "Evolução",
            "content": "Paciente apresentou melhora no quadro X...",
            "created_at": "2025-06-03T15:30:00Z",
            "updated_at": "2025-06-03T15:30:00Z"
        },
        {
            "id": "uuid_nota_1",
            "patient": "uuid_paciente_1",
            "patient_details": { ... },
            "author": "uuid_profissional_1",
            "author_details": { ... },
            "note_type": "Anamnese Inicial",
            "content": "Histórico do paciente coletado...",
            "created_at": "2025-06-01T10:00:00Z",
            "updated_at": "2025-06-01T10:15:00Z"
        }
    ]
    ```
*   **Respostas de Erro:**
    *   `404 Not Found`: Se o paciente com o `{patient_id}` informado não existir ou não pertencer à clínica do usuário.

### 1.2. Criar Nota Clínica para um Paciente

*   **Método:** `POST`
*   **Endpoint:** `/api/patients/{patient_id}/notes/`
*   **Permissões:** Usuário autenticado (profissional/staff) pertencente à mesma clínica do paciente.
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "note_type": "Evolução Diária", // Opcional
        "content": "Conteúdo detalhado da nota clínica..."
    }
    ```
    *   **Observação:** O `patient` é definido pela URL (`{patient_id}`). O `author` e `tenant` são definidos automaticamente com base no usuário autenticado.
*   **Resposta de Sucesso (201 Created):** Detalhes da nota clínica criada.
    ```json
    {
        "id": "uuid_nova_nota",
        "patient": "uuid_paciente_1",
        "patient_details": { ... },
        "author": "uuid_usuario_autenticado",
        "author_details": { ... },
        "note_type": "Evolução Diária",
        "content": "Conteúdo detalhado da nota clínica...",
        "created_at": "...",
        "updated_at": "..."
    }
    ```
*   **Respostas de Erro:**
    *   `400 Bad Request`: Se o conteúdo (`content`) estiver faltando ou for inválido.
    *   `404 Not Found`: Se o paciente (`{patient_id}`) não existir ou não pertencer à clínica do usuário.

### 1.3. Obter Detalhes de uma Nota Clínica

*   **Método:** `GET`
*   **Endpoint:** `/api/patients/{patient_id}/notes/{note_id}/`
*   **Permissões:** Usuário autenticado pertencente à mesma clínica do paciente/nota.
*   **Resposta de Sucesso (200 OK):** Detalhes da nota clínica especificada.

### 1.4. Atualizar Nota Clínica (Parcial ou Completa)

*   **Método:** `PUT` (Completa) ou `PATCH` (Parcial)
*   **Endpoint:** `/api/patients/{patient_id}/notes/{note_id}/`
*   **Permissões:** Usuário autenticado que seja o **autor** da nota.
*   **Corpo da Requisição (JSON):** Campos a serem atualizados (`note_type`, `content`).
*   **Resposta de Sucesso (200 OK):** Detalhes da nota clínica atualizada.
*   **Respostas de Erro:**
    *   `403 Forbidden`: Se o usuário autenticado não for o autor da nota.
    *   `404 Not Found`: Se o paciente ou a nota não existirem ou não pertencerem à clínica.

### 1.5. Deletar Nota Clínica

*   **Método:** `DELETE`
*   **Endpoint:** `/api/patients/{patient_id}/notes/{note_id}/`
*   **Permissões:** Usuário autenticado que seja o **autor** da nota.
*   **Resposta de Sucesso (204 No Content):** Nota deletada com sucesso.
*   **Respostas de Erro:**
    *   `403 Forbidden`: Se o usuário autenticado não for o autor da nota.
    *   `404 Not Found`: Se o paciente ou a nota não existirem ou não pertencerem à clínica.

---

**Próximos Passos no PEP:** A estrutura base para notas clínicas está pronta. Os próximos passos incluirão a adição de outros modelos e endpoints para:
*   Anamnese detalhada.
*   Prescrições.
*   Upload e gerenciamento de documentos/exames.
*   Registro de sinais vitais.
*   Lista de problemas/diagnósticos.
*   Registro de alergias.

