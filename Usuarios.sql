-- PARTE 1: CREAR LOS USUARIOS
CREATE USER superusuario WITH PASSWORD 'superusuarioDo';
CREATE USER gestor WITH PASSWORD 'gestorDo';
CREATE USER cliente WITH PASSWORD 'clienteDo';
CREATE USER invitado WITH PASSWORD 'invitaDo';

-- PARTE 2: CREAR LOS ROLES
CREATE ROLE usuario_admin WITH LOGIN CREATEROLE CREATEDB;
CREATE ROLE usuario_gestor LOGIN;
CREATE ROLE usuario_cliente LOGIN;
CREATE ROLE usuario_invitado LOGIN;

-- PARTE 3: ASIGNAR PERMISOS A LOS ROLES
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO usuario_admin;
GRANT CREATE, USAGE ON SCHEMA public TO usuario_admin;

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM usuario_gestor;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO usuario_gestor;

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM usuario_cliente;
REVOKE USAGE ON SCHEMA information_schema FROM usuario_cliente;
GRANT SELECT ON Tiene, Desea TO usuario_cliente;
GRANT INSERT ON Tiene, Desea, Auditoría TO usuario_cliente;
GRANT DELETE ON Desea TO usuario_cliente;

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM usuario_invitado;
REVOKE USAGE ON SCHEMA information_schema FROM usuario_invitado;
GRANT SELECT ON Grupo, Disco, Canción TO usuario_invitado;

-- PARTE 3': QUITAR PERMISOS DE CREACIÓN 
REVOKE CREATE ON SCHEMA public FROM usuario_gestor;
REVOKE CREATE ON SCHEMA public FROM usuario_cliente;
REVOKE CREATE ON SCHEMA public FROM usuario_invitado;

-- PARTE OPCIONAL: (SOLO USADA DURANTE LA FASE DE PRUEBAS)
--REVOKE usuario_admin FROM superusuario;
--REVOKE usuario_gestor FROM gestor;
--REVOKE usuario_cliente FROM cliente;
--REVOKE usuario_invitado FROM invitado;

-- PARTE FINAL: ASIGNAR USUARIOS A LOS ROLES
GRANT usuario_admin TO superusuario;
GRANT usuario_gestor TO gestor;
GRANT usuario_cliente TO cliente;
GRANT usuario_invitado TO invitado;

--PARTE EXTRA: ASIGNAR TRIGGERS A USUARIOS
GRANT USAGE, SELECT ON SEQUENCE auditoría_id_seq TO superusuario;
GRANT UPDATE ON SEQUENCE auditoría_id_seq TO superusuario;
GRANT USAGE, SELECT ON SEQUENCE auditoría_id_seq TO gestor;
GRANT UPDATE ON SEQUENCE auditoría_id_seq TO gestor;
GRANT USAGE, SELECT ON SEQUENCE auditoría_id_seq TO cliente;
GRANT UPDATE ON SEQUENCE auditoría_id_seq TO cliente;