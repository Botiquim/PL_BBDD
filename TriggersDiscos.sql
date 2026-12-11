--PARTE 1: CREAR TABLA DE AUDITORÍA

CREATE TABLE IF NOT EXISTS Auditoría(
    id SERIAL PRIMARY KEY,
    Tabla_Modificada TEXT NOT NULL,
    Tipo_Evento TEXT NOT NULL,
    Usuario_Modificador TEXT NOT NULL,
    Fecha_Modificación TEXT DEFAULT TO_CHAR(CURRENT_TIMESTAMP, 'DD - MM - YYYY - HH24:MI')
);

--PARTE 2: CREAR TRIGGERS PARA AUDITORÍA

CREATE OR REPLACE FUNCTION auditoría_función()
RETURNS TRIGGER AS $auditoría_fn$
DECLARE
-- No se necesita nada aquí
BEGIN
    INSERT INTO Auditoría(Tabla_Modificada, Tipo_Evento, Usuario_Modificador, Fecha_Modificación)
    VALUES (
        TG_TABLE_NAME,
        TG_OP,
        SESSION_USER,
        TO_CHAR(CURRENT_TIMESTAMP, 'DD - MM - YYYY - HH24:MI')
    );
    RETURN NULL;
END;
$auditoría_fn$ LANGUAGE plpgsql;

CREATE TRIGGER auditoría_trigger_usuario
AFTER INSERT OR UPDATE OR DELETE ON Usuario
FOR EACH ROW
EXECUTE FUNCTION auditoría_función();

CREATE TRIGGER auditoría_trigger_disco
AFTER INSERT OR UPDATE OR DELETE ON Disco
FOR EACH ROW
EXECUTE FUNCTION auditoría_función();

CREATE TRIGGER auditoría_trigger_grupo
AFTER INSERT OR UPDATE OR DELETE ON Grupo
FOR EACH ROW
EXECUTE FUNCTION auditoría_función();

CREATE TRIGGER auditoría_trigger_canción
AFTER INSERT OR UPDATE OR DELETE ON Canción
FOR EACH ROW
EXECUTE FUNCTION auditoría_función();

CREATE TRIGGER auditoría_trigger_desea
AFTER INSERT OR UPDATE OR DELETE ON Desea
FOR EACH ROW
EXECUTE FUNCTION auditoría_función();

CREATE TRIGGER auditoría_trigger_tiene
AFTER INSERT OR UPDATE OR DELETE ON Tiene
FOR EACH ROW
EXECUTE FUNCTION auditoría_función();

CREATE TRIGGER auditoría_trigger_ediciones
AFTER INSERT OR UPDATE OR DELETE ON Ediciones
FOR EACH ROW
EXECUTE FUNCTION auditoría_función(); 


--PARTE 3: CREAR TRIGGER PARA BORRAR DESEOS

CREATE OR REPLACE FUNCTION manejar_deseos()
RETURNS TRIGGER AS $mnj_deseos$
DECLARE
-- No se necesita nada aquí
BEGIN
    DELETE FROM Desea
    WHERE Nombre_Usuario = NEW.Nombre_Usuario
      AND Título_Disco = NEW.Título_Disco
      AND Año_publicación = NEW.Año_publicación;

    RETURN NEW;
END;
$mnj_deseos$ LANGUAGE plpgsql;

CREATE TRIGGER borrar_de_deseos
AFTER INSERT ON Tiene
FOR EACH ROW
EXECUTE FUNCTION manejar_deseos();
