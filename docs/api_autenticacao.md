# Documentação da API de Autenticação - E-Digital SaaS

Este documento descreve como utilizar os endpoints da API de autenticação do sistema E-Digital.

**URL Base da API:** `/api/auth/`

## 1. Registro de Novo Usuário

Permite registrar um novo usuário associado a uma clínica (tenant) existente.

*   **Endpoint:** `POST /api/auth/register/`
*   **Permissões:** Aberto (Qualquer um pode registrar inicialmente).
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "username": "nome_usuario_unico",
        "email": "usuario@email.com",
        "password": "senha_forte",
        "password2": "senha_forte",
        "first_name": "Nome",
        "last_name": "Sobrenome",
        "tenant_id": "uuid_da_clinica_existente" 
    }
    ```
*   **Campos:**
    *   `username`: Nome de usuário único no sistema.
    *   `email`: Endereço de e-mail único (usado para login).
    *   `password`: Senha desejada.
    *   `password2`: Confirmação da senha.
    *   `first_name`: Primeiro nome do usuário.
    *   `last_name`: Sobrenome do usuário.
    *   `tenant_id`: O UUID da clínica (Tenant) à qual este usuário será associado. A clínica deve existir e estar ativa.
*   **Resposta de Sucesso (201 Created):**
    ```json
    {
        "id": "uuid_do_novo_usuario",
        "username": "nome_usuario_unico",
        "email": "usuario@email.com",
        "first_name": "Nome",
        "last_name": "Sobrenome",
        "tenant_id": "uuid_da_clinica_existente"
    }
    ```
*   **Respostas de Erro:**
    *   `400 Bad Request`: Se os dados forem inválidos (senhas não coincidem, e-mail já existe, tenant inválido, etc.).

## 2. Login (Obter Tokens JWT)

Permite que um usuário registrado obtenha tokens JWT (Access e Refresh) para autenticação.

*   **Endpoint:** `POST /api/auth/login/`
*   **Permissões:** Aberto.
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "email": "usuario@email.com",
        "password": "senha_do_usuario"
    }
    ```
*   **Campos:**
    *   `email`: O e-mail usado no registro.
    *   `password`: A senha do usuário.
*   **Resposta de Sucesso (200 OK):**
    ```json
    {
        "refresh": "<refresh_token>",
        "access": "<access_token>"
    }
    ```
    *   `access`: Token de acesso de curta duração. Deve ser enviado no cabeçalho `Authorization: Bearer <access_token>` em requisições subsequentes.
    *   `refresh`: Token de atualização de longa duração. Usado para obter novos tokens de acesso.
*   **Respostas de Erro:**
    *   `401 Unauthorized`: Se as credenciais (email/senha) forem inválidas.

## 3. Atualizar Token de Acesso

Permite obter um novo token de acesso usando um token de atualização válido.

*   **Endpoint:** `POST /api/auth/token/refresh/`
*   **Permissões:** Aberto.
*   **Corpo da Requisição (JSON):**
    ```json
    {
        "refresh": "<refresh_token_valido>"
    }
    ```
*   **Resposta de Sucesso (200 OK):**
    ```json
    {
        "access": "<novo_access_token>"
    }
    ```
*   **Respostas de Erro:**
    *   `401 Unauthorized`: Se o refresh token for inválido ou expirado.

## 4. Obter Dados do Usuário Autenticado

Retorna os detalhes do usuário atualmente autenticado (com base no token de acesso).

*   **Endpoint:** `GET /api/auth/me/`
*   **Permissões:** Requer Autenticação (Token JWT válido no cabeçalho `Authorization`).
*   **Cabeçalho da Requisição:**
    `Authorization: Bearer <access_token>`
*   **Resposta de Sucesso (200 OK):**
    ```json
    {
        "id": "uuid_do_usuario",
        "username": "nome_usuario_unico",
        "email": "usuario@email.com",
        "first_name": "Nome",
        "last_name": "Sobrenome",
        "tenant": "uuid_da_clinica_associada",
        "tenant_name": "Nome da Clínica",
        "is_active": true,
        "is_staff": false,
        "date_joined": "timestamp_de_criacao"
    }
    ```
*   **Respostas de Erro:**
    *   `401 Unauthorized`: Se o token for inválido, expirado ou não fornecido.

## Notas Importantes

*   **Multi-Tenancy:** O registro associa o usuário a uma clínica específica (`tenant_id`). Operações futuras dentro do sistema (agendamentos, prontuários, etc.) devem ser filtradas com base no `tenant` do usuário autenticado para garantir o isolamento dos dados.
*   **Segurança:** Utilize HTTPS em todas as comunicações. Armazene os tokens JWT de forma segura no cliente (frontend).

