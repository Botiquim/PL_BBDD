import psycopg2
import sys
import pytest
from psycopg2 import sql


class ExcepcionPuerto(Exception):
    pass

def conexiónConParámetros():
    "Le pide al usuario unos parámetros que debe completar para conectarse a la base de datos."

    try:
        puerto = int(input("Inserte el número de puerto: "))
        if puerto < 1024 or puerto > 65535:
            raise ValueError
        else:
            return puerto
    except ValueError:
        raise ExcepcionPuerto          

 
def peticiónConParámetros():
    "Pide los parámetros de conexión."
    host = 'localhost'
    puerto = conexiónConParámetros()
    base_de_datos = 'pl3marcosivanmiguel'
    usuario = input("Introduce el nombre de Usuario: ")
    contraseña = input("Introduce la contraseña: ")
    return (host, puerto, usuario, contraseña, base_de_datos)

def main():
    try: 
        (host, puerto, usuario, contraseña, base_de_datos) = peticiónConParámetros()
        connstring = f'host={host} port={puerto} user={usuario} password={contraseña} dbname={base_de_datos}'
        conn = psycopg2.connect(connstring)
        print(f"Conexión exitosa como {usuario}.")
        cur = conn.cursor()

        if usuario.lower() == 'superusuario':
            print('Bienvenido superusuario, ¿qué desea hacer para probar sus permisos?')
            salir = False
            while not salir:
                case = input("0. Salir.\n1. Crear un nuevo usuario.\n2. Ver los usuarios existentes.\n3. Elimina un usuario de la base de datos \n4. Crear una tabla en la base de datos.\n5. Ver las tablas existentes.\n6. Eliminar una tabla.\n7. Ver el contenido de una tabla.\n8. Insertar un nuevo valor en una tabla.\n9. Borrar un valor de una tabla.\n10. Realizar consultas.\n\n")

                if case == "0":
                    salir = True
                    print("Saliendo del programa...")
                
                elif case == "1":
                    #OPCIÓN 1: CREA UN NUEVO USUARIO
                    nuevo_usuario = input("Ingrese el nombre del nuevo usuario: ")
                    nueva_contraseña = input("Ingrese la contraseña del nuevo usuario: ")
                    try:
                        cur.execute(sql.SQL("CREATE USER {} WITH PASSWORD %s;").format(sql.Identifier(nuevo_usuario)), [nueva_contraseña])
                        conn.commit()
                        print(f"Usuario {nuevo_usuario} creado con éxito.")
                    except psycopg2.Error as e:
                        print(f"Error al crear el usuario: {e}")
                
                elif case == "2":
                    #OPCIÓN 2: VER LOS USUARIOS EXISTENTES
                    try:
                        cur.execute("SELECT rolname FROM pg_roles WHERE rolcanlogin = true;")
                        roles = cur.fetchall()

                        print("Aquí están los usuarios existentes:")
                        for role in roles:
                            print(f"- {role[0]}")

                    except psycopg2.Error as e:
                        print(f"Error al obtener la lista de usuarios: {e}")

                elif case == "3":
                    #OPCIÓN 3: ELIMINAR UN USUARIO
                    try:
                        usuario_a_eliminar = input("Ingrese el nombre del usuario que desea eliminar: ")
                        
                        #1. Verifica la existencia del usuario.
                        cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s;", (usuario_a_eliminar,))
                        usuario_existe = cur.fetchone()

                        if not usuario_existe:
                            print(f"El usuario {usuario_a_eliminar} no existe.")
                            continue
                        
                        #2. En ese caso, elimina el usuario.
                        cur.execute(sql.SQL("DROP USER IF EXISTS {};").format(sql.Identifier(usuario_a_eliminar)))
                        conn.commit()
                        print(f"Usuario {usuario_a_eliminar} eliminado con éxito.")
                    except psycopg2.Error as e:
                        print(f"Error al eliminar el usuario: {e}")

                elif case == "4":
                    #OPCIÓN 4: CREAR UNA TABLA
                    try:
                        Nombretabla = input("Ingrese el nombre de la tabla: ")
                        columnas = input("Ingrese las columnas y atributos (ejemplo: name TEXT NOT NULL, age INT, salary REAL): ")
                        cur.execute(sql.SQL("""
                            CREATE TABLE public.{} (
                                id SERIAL PRIMARY KEY,
                                {}
                            );
                        """).format(sql.Identifier(Nombretabla), sql.SQL(columnas)))
                        conn.commit()
                        print("Tabla pública creada con éxito.")
                    except psycopg2.Error as e:
                        print(f"Error al crear la tabla: {e}")
                
                elif case == "5":
                    #OPCIÓN 5: VER LAS TABLAS DE LA BASE DE DATOS
                    try:
                        cur.execute("""
                            SELECT schemaname, tablename
                            FROM pg_catalog.pg_tables
                            WHERE schemaname = 'public';
                        """)
                        tablas = cur.fetchall()

                        print("Aquí están las tablas existentes:")
                        for tabla in tablas:
                            print(f"-{tabla[1]}")
                        
                        input_columnas = input("¿Desea ver las columnas de alguna tabla? (s/n): ")
                        if input_columnas.lower() == 's':
                                tabla_a_ver = input("Ingrese el nombre de la tabla para ver sus columnas: ")
                                cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_ver}';")
                                columnas = cur.fetchall()
                                print(f"Columnas de la tabla {tabla_a_ver}:")
                                for columna in columnas:
                                    print(f"- {columna[0]}")
                        else:
                            print("No se han mostrado las columnas de las tablas.")

                    except psycopg2.Error as e:
                        print(f"Error al obtener la lista de tablas: {e}")
                
                elif case == "6":
                    #OPCIÓN 6: ELIMINAR UNA TABLA
                    tabla_a_eliminar = input("Ingrese el nombre de la tabla que desea eliminar: ")
                    try:
                        cur.execute(sql.SQL("DROP TABLE IF EXISTS {};").format(sql.Identifier(tabla_a_eliminar)))
                        conn.commit()
                        print(f"Tabla {tabla_a_eliminar} eliminada con éxito.")
                    except psycopg2.Error as e:
                        print(f"Error al eliminar la tabla: {e}")
                
                elif case == "7":
                    #OPCIÓN 7: VER EL CONTENIDO DE UNA TABLA
                    tabla_a_ver = input("Ingrese el nombre de la tabla para ver su contenido: ")
                    try:
                        cur.execute(f"SELECT * FROM {tabla_a_ver};")
                        resultados = cur.fetchall()

                        if resultados:
                            print(f"Contenido de la tabla {tabla_a_ver}:")
                            for fila in resultados:
                                print(fila)
                        else:
                            print(f"No hay registros en la tabla {tabla_a_ver}.")
                    except psycopg2.Error as e:
                        print(f"Error al obtener el contenido de la tabla: {e}")

                elif case == "8":
                    #OPCIÓN 8: INSERTAR UN NUEVO VALOR EN UNA TABLA
                    try:
                        tabla_a_insertar = input("Ingrese el nombre de la tabla en la que desea insertar un valor: ")
                        
                        #1. Obtener las columnas de la tabla seleccionada
                        cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_insertar}';")
                        columnas = cur.fetchall()
                        
                        if not columnas:
                            print(f"No se encontraron columnas para la tabla {tabla_a_insertar}.")
                            continue

                        #2. Mostrar las columnas de la tabla y pedir los valores
                        print(f"Las columnas de la tabla {tabla_a_insertar} son:")
                        columnas_nombres = [columna[0] for columna in columnas]
                        print(", ".join(columnas_nombres))

                        valores = []
                        for columna in columnas_nombres:
                            valor = input(f"Ingrese el valor para la columna '{columna}': ")
                            valores.append(valor)

                        #3. Preparar la consulta de inserción
                        consulta = f"INSERT INTO {tabla_a_insertar} ({', '.join(columnas_nombres)}) VALUES ({', '.join(['%s'] * len(valores))});"
                        cur.execute(consulta, valores)
                        conn.commit()
                        print(f"Valor insertado con éxito en la tabla {tabla_a_insertar}.")

                    except psycopg2.Error as e:
                        print(f"Error al insertar el valor en la tabla: {e}")
                
                
                elif case == "9":
                    #OPCIÓN 9: BORRAR UN VALOR DE UNA TABLA
                    try:
                        tabla_a_borrar = input("Ingrese el nombre de la tabla de la que desea borrar un valor: ")

                        #1. Obtener las columnas que forman parte de la clave primaria para la tabla seleccionada
                        cur.execute("""
                            SELECT kcu.column_name
                            FROM information_schema.key_column_usage kcu
                            JOIN information_schema.table_constraints tc
                            ON kcu.constraint_name = tc.constraint_name
                            WHERE tc.table_name = %s AND tc.constraint_type = 'PRIMARY KEY';
                        """, (tabla_a_borrar,))
                        columnas_clave = cur.fetchall()

                        if not columnas_clave:
                            print(f"No se encontró una clave primaria en la tabla {tabla_a_borrar}.")
                            continue

                        #2. Si hay una clave primaria compuesta, pedir el valor de cada columna clave
                        valores_clave = []
                        for columna in columnas_clave:
                            valor = input(f"Ingrese el valor de la clave primaria del objeto que desea borrar en la columna '{columna[0]}': ")
                            valores_clave.append(valor)

                        #3. Preparar la consulta de eliminación usando las columnas clave
                        condiciones = " AND ".join([f"{columna[0]} = %s" for columna in columnas_clave])
                        consulta = f"DELETE FROM {tabla_a_borrar} WHERE {condiciones};"
                        cur.execute(consulta, valores_clave)
                        conn.commit()

                        print(f"Registro con las claves {valores_clave} borrado con éxito de la tabla {tabla_a_borrar}.")
                    except psycopg2.Error as e:
                        print(f"Error al borrar el valor en la tabla: {e}")

                elif case == "10":
                    #OPCIÓN 10: REALIZAR CONSULTAS DE LA PRÁCTICA 2
                    try:
                        menu2 = False
                        while not menu2:
                            print("\n*** MENÚ DE CONSULTAS ***")
                            print("1. Mostrar los discos que tengan más de 5 canciones")
                            print("2. Mostrar los vinilos que tiene el usuario 'Juan García Gómez'")
                            print("3. Disco con mayor duración de la colección")
                            print("4. Discos que tiene en su lista de deseos 'Juan García Gómez'")
                            print("5. Mostrar los discos publicados entre 1970 y 1972")
                            print("6. Listar los grupos que han publicado discos del género 'Electronic'")
                            print("7. Lista de discos con la duración total del mismo, editados antes del año 2000")
                            print("8. Listar las ediciones de discos deseados por Lorena Sáez Pérez y Juan García Gómez")
                            print("9. Listar los grupos con más de 5 ediciones de sus discos")
                            print("10. Lista del usuario que más discos tiene en la base de datos")
                            print("0. Salir")

                            opcion = input("Seleccione una opción (0-10): ")

                            if opcion == "1":
                                consulta = 'SELECT DISTINCT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING COUNT(Canción.Título_Canción) > 5;'
                                menu2 = True

                            elif opcion == "2":
                                consulta = 'SELECT DISTINCT Tiene.Formato, Tiene.País, Tiene.Año_Edición, Tiene.Título_Disco FROM Tiene JOIN Usuario ON Tiene.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\' AND Tiene.Formato = \'Vinyl\';'
                                menu2 = True

                            elif opcion == "3":
                                consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING SUM(Canción.Duración) = (SELECT MAX(TotalDuración) FROM (SELECT SUM(Canción.Duración) AS TotalDuración FROM Canción JOIN Disco ON Canción.Título_Disco = Disco.Título_Disco GROUP BY Canción.Título_Disco, Disco.Año_publicación) AS DuracionesTotales);'
                                menu2 = True

                            elif opcion == "4":
                                consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Desea JOIN Disco ON Desea.Título_Disco = Disco.Título_Disco AND Desea.Año_publicación = Disco.Año_publicación JOIN Grupo ON Disco.Nombre_Grupo = Grupo.Nombre_Grupo JOIN Usuario ON Desea.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\';'
                                menu2 = True

                            elif opcion == "5":
                                consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, Ediciones.Formato, Ediciones.País, Ediciones.Año_Edición FROM Disco JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco AND Disco.Año_publicación = Ediciones.Año_publicación WHERE Disco.Año_publicación BETWEEN 1970 AND 1972 ORDER BY Disco.Año_publicación;'
                                menu2 = True

                            elif opcion == "6":
                                consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Géneros_Disco ON Disco.Título_Disco = Géneros_Disco.Título_Disco AND Disco.Año_publicación = Géneros_Disco.Año_publicación WHERE Géneros_Disco.Nombre_Género LIKE \'%Electronic%\';'
                                menu2 = True

                            elif opcion == "7":
                                consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, TO_CHAR(SUM(Canción.Duración), \'MI:SS\') AS "Duración total del disco." FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco WHERE Ediciones.Año_Edición < 2000 GROUP BY Disco.Título_Disco, Disco.Año_publicación ORDER BY Disco.Año_publicación;'
                                menu2 = True

                            elif opcion == "8":
                                consulta = 'SELECT DISTINCT e.Título_Disco AS  "Título del Disco", e.Año_publicación AS "Año de Publicación", e.Año_Edición AS "Año de Edición", e.País AS "País de Edición", e.Formato AS "Formato" FROM Desea d JOIN Usuario u1 ON d.Nombre_Usuario = u1.Nombre_Usuario JOIN Tiene t ON d.Título_Disco = t.Título_Disco AND d.Año_publicación = t.Año_publicación JOIN Usuario u2 ON t.Nombre_Usuario = u2.Nombre_Usuario JOIN Ediciones e ON t.Título_Disco = e.Título_Disco AND t.Año_publicación = e.Año_publicación AND t.Año_Edición = e.Año_Edición AND t.País = e.País AND t.Formato = e.Formato WHERE u1.Nombre = \'Lorena Sáez Pérez\' AND u2.Nombre = \'Juan García Gómez\';'
                                menu2 = True

                            elif opcion == "9":
                                consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Ediciones ON Disco.Año_publicación = Ediciones.Año_publicación AND Disco.Título_Disco = Ediciones.Título_Disco GROUP BY Grupo.Nombre_Grupo HAVING COUNT(Ediciones.Título_Disco) > 5;'
                                menu2 = True

                            elif opcion == "10":
                                consulta = 'SELECT Usuario.Nombre, COUNT(Tiene.Título_Disco) AS "Número de discos" FROM Usuario JOIN Tiene ON Usuario.Nombre_Usuario = Tiene.Nombre_Usuario GROUP BY Usuario.Nombre HAVING COUNT(Tiene.Título_Disco) = (SELECT MAX(ContadorDiscos) FROM (SELECT COUNT(Título_Disco) AS ContadorDiscos FROM Tiene GROUP BY Nombre_Usuario) AS DiscosMaximos);'
                                menu2 = True

                            elif opcion == "0":
                                print("Saliendo del programa.")
                                menu2 = True
                            else:
                                print("Opción no válida. Intenta de nuevo.")

                        cur.execute(consulta)
                        resultados = cur.fetchall()

                        if resultados:
                            print("Resultados de la consulta:")
                            for fila in resultados:
                                print(fila)
                        else:
                            print("La consulta no devolvió resultados.")
                    except psycopg2.Error as e:
                        print(f"Error al realizar la consulta: {e}")

                else:
                    print("Opción no válida. Inténtalo de nuevo.")

        if usuario.lower() == 'gestor':
            print('Bienvenido gestor, ¿qué desea hacer para probar sus permisos?')
            salir = False
            while not salir:
                case = input("0. Salir.\n1. Crear un nuevo usuario. (NO DEBERÍA PODER HACER ESTO.) \n2. Ver los usuarios existentes. \n3. Elimina un usuario de la base de datos. (NO DEBERÍA PODER HACER ESTO.) \n4. Crear una tabla en la base de datos. (NO DEBERÍA PODER HACER ESTO.) \n5. Ver las tablas existentes.\n6. Eliminar una tabla. (NO DEBERÍA PODER HACER ESTO.) \n7. Ver el contenido de una tabla.\n8. Insertar un nuevo valor en una tabla.\n9. Borrar un valor de una tabla.\n10. Realizar consultas.\n\n")

                if case == "0":
                    salir = True
                    print("Saliendo del programa...")
                
                elif case == "1":
                    #OPCIÓN 1: CREA UN NUEVO USUARIO
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                        nuevo_usuario = input("Ingrese el nombre del nuevo usuario: ")
                        nueva_contraseña = input("Ingrese la contraseña del nuevo usuario: ")
                        try:
                            cur.execute(sql.SQL("CREATE USER {} WITH PASSWORD %s;").format(sql.Identifier(nuevo_usuario)), [nueva_contraseña])
                            conn.commit()
                            print(f"Usuario {nuevo_usuario} creado con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al crear el usuario: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "2":
                    #OPCIÓN 2: VER LOS USUARIOS EXISTENTES
                    try:
                        cur.execute("SELECT rolname FROM pg_roles WHERE rolcanlogin = true;")
                        roles = cur.fetchall()

                        print("Aquí están los usuarios existentes:")
                        for role in roles:
                            print(f"- {role[0]}")

                    except psycopg2.Error as e:
                        print(f"Error al obtener la lista de usuarios: {e}")

                elif case == "3":
                    #OPCIÓN 3: ELIMINAR UN USUARIO
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                        try:
                            usuario_a_eliminar = input("Ingrese el nombre del usuario que desea eliminar: ")
                            
                            #1. Verifica la existencia del usuario.
                            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s;", (usuario_a_eliminar,))
                            usuario_existe = cur.fetchone()

                            if not usuario_existe:
                                print(f"El usuario {usuario_a_eliminar} no existe.")
                                continue
                            
                            #2. En ese caso, elimina el usuario.
                            cur.execute(sql.SQL("DROP USER IF EXISTS {};").format(sql.Identifier(usuario_a_eliminar)))
                            conn.commit()
                            print(f"Usuario {usuario_a_eliminar} eliminado con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al eliminar el usuario: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "4":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 4: CREAR UNA TABLA
                        try:
                            Nombretabla = input("Ingrese el nombre de la tabla: ")
                            columnas = input("Ingrese las columnas y atributos (ejemplo: name TEXT NOT NULL, age INT, salary REAL): ")
                            cur.execute(sql.SQL("""
                                CREATE TABLE public.{} (
                                    id SERIAL PRIMARY KEY,
                                    {}
                                );
                            """).format(sql.Identifier(Nombretabla), sql.SQL(columnas)))
                            conn.commit()
                            print("Tabla pública creada con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al crear la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "5":
                    #OPCIÓN 5: VER LAS TABLAS DE LA BASE DE DATOS
                    try:
                        cur.execute("""
                            SELECT schemaname, tablename
                            FROM pg_catalog.pg_tables
                            WHERE schemaname = 'public';
                        """)
                        tablas = cur.fetchall()

                        print("Aquí están las tablas existentes:")
                        for tabla in tablas:
                            print(f"-{tabla[1]}")
                        
                        input_columnas = input("¿Desea ver las columnas de alguna tabla? (s/n): ")
                        if input_columnas.lower() == 's':
                                tabla_a_ver = input("Ingrese el nombre de la tabla para ver sus columnas: ")
                                cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_ver}';")
                                columnas = cur.fetchall()
                                print(f"Columnas de la tabla {tabla_a_ver}:")
                                for columna in columnas:
                                    print(f"- {columna[0]}")
                        else:
                            print("No se han mostrado las columnas de las tablas.")

                    except psycopg2.Error as e:
                        print(f"Error al obtener la lista de tablas: {e}")
                
                elif case == "6":
                    
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 6: ELIMINAR UNA TABLA
                        tabla_a_eliminar = input("Ingrese el nombre de la tabla que desea eliminar: ")
                        try:
                            cur.execute(sql.SQL("DROP TABLE IF EXISTS {};").format(sql.Identifier(tabla_a_eliminar)))
                            conn.commit()
                            print(f"Tabla {tabla_a_eliminar} eliminada con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al eliminar la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "7":
                    #OPCIÓN 7: VER EL CONTENIDO DE UNA TABLA
                    tabla_a_ver = input("Ingrese el nombre de la tabla para ver su contenido: ")
                    try:
                        cur.execute(f"SELECT * FROM {tabla_a_ver};")
                        resultados = cur.fetchall()

                        if resultados:
                            print(f"Contenido de la tabla {tabla_a_ver}:")
                            for fila in resultados:
                                print(fila)
                        else:
                            print(f"No hay registros en la tabla {tabla_a_ver}.")
                    except psycopg2.Error as e:
                        print(f"Error al obtener el contenido de la tabla: {e}")

                elif case == "8":
                    #OPCIÓN 8: INSERTAR UN NUEVO VALOR EN UNA TABLA
                    try:
                        tabla_a_insertar = input("Ingrese el nombre de la tabla en la que desea insertar un valor: ")
                        
                        #1. Obtener las columnas de la tabla seleccionada
                        cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_insertar}';")
                        columnas = cur.fetchall()
                        
                        if not columnas:
                            print(f"No se encontraron columnas para la tabla {tabla_a_insertar}.")
                            continue

                        #2. Mostrar las columnas de la tabla y pedir los valores
                        print(f"Las columnas de la tabla {tabla_a_insertar} son:")
                        columnas_nombres = [columna[0] for columna in columnas]
                        print(", ".join(columnas_nombres))

                        valores = []
                        for columna in columnas_nombres:
                            valor = input(f"Ingrese el valor para la columna '{columna}': ")
                            valores.append(valor)

                        #3. Preparar la consulta de inserción
                        consulta = f"INSERT INTO {tabla_a_insertar} ({', '.join(columnas_nombres)}) VALUES ({', '.join(['%s'] * len(valores))});"
                        cur.execute(consulta, valores)
                        conn.commit()
                        print(f"Valor insertado con éxito en la tabla {tabla_a_insertar}.")

                    except psycopg2.Error as e:
                        print(f"Error al insertar el valor en la tabla: {e}")
                
                elif case == "9":
                    #OPCIÓN 9: BORRAR UN VALOR DE UNA TABLA
                    try:
                        tabla_a_borrar = input("Ingrese el nombre de la tabla de la que desea borrar un valor: ")

                        #1. Obtener las columnas que forman parte de la clave primaria para la tabla seleccionada
                        cur.execute("""
                            SELECT kcu.column_name
                            FROM information_schema.key_column_usage kcu
                            JOIN information_schema.table_constraints tc
                            ON kcu.constraint_name = tc.constraint_name
                            WHERE tc.table_name = %s AND tc.constraint_type = 'PRIMARY KEY';
                        """, (tabla_a_borrar,))
                        columnas_clave = cur.fetchall()

                        if not columnas_clave:
                            print(f"No se encontró una clave primaria en la tabla {tabla_a_borrar}.")
                            continue

                        #2. Si hay una clave primaria compuesta, pedir el valor de cada columna clave
                        valores_clave = []
                        for columna in columnas_clave:
                            valor = input(f"Ingrese el valor de la clave primaria del objeto que desea borrar en la columna '{columna[0]}': ")
                            valores_clave.append(valor)

                        #3. Preparar la consulta de eliminación usando las columnas clave
                        condiciones = " AND ".join([f"{columna[0]} = %s" for columna in columnas_clave])
                        consulta = f"DELETE FROM {tabla_a_borrar} WHERE {condiciones};"
                        cur.execute(consulta, valores_clave)
                        conn.commit()

                        print(f"Registro con las claves {valores_clave} borrado con éxito de la tabla {tabla_a_borrar}.")
                    except psycopg2.Error as e:
                        print(f"Error al borrar el valor en la tabla: {e}")

                elif case == "10":
                    #OPCIÓN 10: REALIZAR CONSULTAS DE LA PRÁCTICA 2
                    try:
                        menu2 = False
                        while not menu2:
                            print("\n*** MENÚ DE CONSULTAS ***")
                            print("1. Mostrar los discos que tengan más de 5 canciones")
                            print("2. Mostrar los vinilos que tiene el usuario 'Juan García Gómez'")
                            print("3. Disco con mayor duración de la colección")
                            print("4. Discos que tiene en su lista de deseos 'Juan García Gómez'")
                            print("5. Mostrar los discos publicados entre 1970 y 1972")
                            print("6. Listar los grupos que han publicado discos del género 'Electronic'")
                            print("7. Lista de discos con la duración total del mismo, editados antes del año 2000")
                            print("8. Listar las ediciones de discos deseados por Lorena Sáez Pérez y Juan García Gómez")
                            print("9. Listar los grupos con más de 5 ediciones de sus discos")
                            print("10. Lista del usuario que más discos tiene en la base de datos")
                            print("0. Salir")

                            opcion = input("Seleccione una opción (0-10): ")

                            if opcion == "1":
                                consulta = 'SELECT DISTINCT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING COUNT(Canción.Título_Canción) > 5;'
                                menu2 = True

                            elif opcion == "2":
                                consulta = 'SELECT DISTINCT Tiene.Formato, Tiene.País, Tiene.Año_Edición, Tiene.Título_Disco FROM Tiene JOIN Usuario ON Tiene.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\' AND Tiene.Formato = \'Vinyl\';'
                                menu2 = True

                            elif opcion == "3":
                                consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING SUM(Canción.Duración) = (SELECT MAX(TotalDuración) FROM (SELECT SUM(Canción.Duración) AS TotalDuración FROM Canción JOIN Disco ON Canción.Título_Disco = Disco.Título_Disco GROUP BY Canción.Título_Disco, Disco.Año_publicación) AS DuracionesTotales);'
                                menu2 = True

                            elif opcion == "4":
                                consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Desea JOIN Disco ON Desea.Título_Disco = Disco.Título_Disco AND Desea.Año_publicación = Disco.Año_publicación JOIN Grupo ON Disco.Nombre_Grupo = Grupo.Nombre_Grupo JOIN Usuario ON Desea.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\';'
                                menu2 = True

                            elif opcion == "5":
                                consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, Ediciones.Formato, Ediciones.País, Ediciones.Año_Edición FROM Disco JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco AND Disco.Año_publicación = Ediciones.Año_publicación WHERE Disco.Año_publicación BETWEEN 1970 AND 1972 ORDER BY Disco.Año_publicación;'
                                menu2 = True

                            elif opcion == "6":
                                consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Géneros_Disco ON Disco.Título_Disco = Géneros_Disco.Título_Disco AND Disco.Año_publicación = Géneros_Disco.Año_publicación WHERE Géneros_Disco.Nombre_Género LIKE \'%Electronic%\';'
                                menu2 = True

                            elif opcion == "7":
                                consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, TO_CHAR(SUM(Canción.Duración), \'MI:SS\') AS "Duración total del disco." FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco WHERE Ediciones.Año_Edición < 2000 GROUP BY Disco.Título_Disco, Disco.Año_publicación ORDER BY Disco.Año_publicación;'
                                menu2 = True

                            elif opcion == "8":
                                consulta = 'SELECT DISTINCT e.Título_Disco AS  "Título del Disco", e.Año_publicación AS "Año de Publicación", e.Año_Edición AS "Año de Edición", e.País AS "País de Edición", e.Formato AS "Formato" FROM Desea d JOIN Usuario u1 ON d.Nombre_Usuario = u1.Nombre_Usuario JOIN Tiene t ON d.Título_Disco = t.Título_Disco AND d.Año_publicación = t.Año_publicación JOIN Usuario u2 ON t.Nombre_Usuario = u2.Nombre_Usuario JOIN Ediciones e ON t.Título_Disco = e.Título_Disco AND t.Año_publicación = e.Año_publicación AND t.Año_Edición = e.Año_Edición AND t.País = e.País AND t.Formato = e.Formato WHERE u1.Nombre = \'Lorena Sáez Pérez\' AND u2.Nombre = \'Juan García Gómez\';'
                                menu2 = True

                            elif opcion == "9":
                                consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Ediciones ON Disco.Año_publicación = Ediciones.Año_publicación AND Disco.Título_Disco = Ediciones.Título_Disco GROUP BY Grupo.Nombre_Grupo HAVING COUNT(Ediciones.Título_Disco) > 5;'
                                menu2 = True

                            elif opcion == "10":
                                consulta = 'SELECT Usuario.Nombre, COUNT(Tiene.Título_Disco) AS "Número de discos" FROM Usuario JOIN Tiene ON Usuario.Nombre_Usuario = Tiene.Nombre_Usuario GROUP BY Usuario.Nombre HAVING COUNT(Tiene.Título_Disco) = (SELECT MAX(ContadorDiscos) FROM (SELECT COUNT(Título_Disco) AS ContadorDiscos FROM Tiene GROUP BY Nombre_Usuario) AS DiscosMaximos);'
                                menu2 = True

                            elif opcion == "0":
                                print("Saliendo del programa.")
                                menu2 = True
                            else:
                                print("Opción no válida. Intenta de nuevo.")

                        cur.execute(consulta)
                        resultados = cur.fetchall()

                        if resultados:
                            print("Resultados de la consulta:")
                            for fila in resultados:
                                print(fila)
                        else:
                            print("La consulta no devolvió resultados.")
                    except psycopg2.Error as e:
                        print(f"Error al realizar la consulta: {e}")

                else:
                    print("Opción no válida. Inténtalo de nuevo.")

        if usuario.lower() == 'cliente':
            print('Bienvenido cliente, ¿qué desea hacer para probar sus permisos?')
            salir = False
            while not salir:
                case = input("0. Salir.\n1. Crear un nuevo usuario. (NO DEBERÍA PODER HACER ESTO.) \n2. Ver los usuarios existentes. \n3. Elimina un usuario de la base de datos. (NO DEBERÍA PODER HACER ESTO.) \n4. Crear una tabla en la base de datos. (NO DEBERÍA PODER HACER ESTO.) \n5. Ver las tablas existentes.\n6. Eliminar una tabla. (NO DEBERÍA PODER HACER ESTO.)\n7. Ver el contenido de una tabla. (RESTRINGIDO A LAS TABLAS 'tiene' Y 'desea'.)\n8. Insertar un nuevo valor en una tabla. (RESTRINGIDO A LA TABLA 'tiene'.)\n9. Borrar un valor de una tabla. (NO DEBERÍA PODER HACER ESTO.) \n10. Realizar consultas. (NO DEBERÍA PODER HACER ESTO.)\n\n")

                if case == "0":
                    salir = True
                    print("Saliendo del programa...")
                
                elif case == "1":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 1: CREA UN NUEVO USUARIO
                        nuevo_usuario = input("Ingrese el nombre del nuevo usuario: ")
                        nueva_contraseña = input("Ingrese la contraseña del nuevo usuario: ")
                        try:
                            cur.execute(sql.SQL("CREATE USER {} WITH PASSWORD %s;").format(sql.Identifier(nuevo_usuario)), [nueva_contraseña])
                            conn.commit()
                            print(f"Usuario {nuevo_usuario} creado con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al crear el usuario: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "2":
                    #OPCIÓN 2: VER LOS USUARIOS EXISTENTES
                    try:
                        cur.execute("SELECT rolname FROM pg_roles WHERE rolcanlogin = true;")
                        roles = cur.fetchall()
                        print("Aquí están los usuarios existentes:")
                        for role in roles:
                            print(f"- {role[0]}")
                    except psycopg2.Error as e:
                        print(f"Error al obtener la lista de usuarios: {e}")
          

                elif case == "3":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 3: ELIMINAR UN USUARIO
                        try:
                            usuario_a_eliminar = input("Ingrese el nombre del usuario que desea eliminar: ")
                            
                            #1. Verifica la existencia del usuario.
                            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s;", (usuario_a_eliminar,))
                            usuario_existe = cur.fetchone()

                            if not usuario_existe:
                                print(f"El usuario {usuario_a_eliminar} no existe.")
                                continue
                            
                            #2. En ese caso, elimina el usuario.
                            cur.execute(sql.SQL("DROP USER IF EXISTS {};").format(sql.Identifier(usuario_a_eliminar)))
                            conn.commit()
                            print(f"Usuario {usuario_a_eliminar} eliminado con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al eliminar el usuario: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "4":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 4: CREAR UNA TABLA
                        try:
                            Nombretabla = input("Ingrese el nombre de la tabla: ")
                            columnas = input("Ingrese las columnas y atributos (ejemplo: name TEXT NOT NULL, age INT, salary REAL): ")
                            cur.execute(sql.SQL("""
                                CREATE TABLE public.{} (
                                    id SERIAL PRIMARY KEY,
                                    {}
                                );
                            """).format(sql.Identifier(Nombretabla), sql.SQL(columnas)))
                            conn.commit()
                            print("Tabla pública creada con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al crear la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "5":
                    #OPCIÓN 5: VER LAS TABLAS DE LA BASE DE DATOS
                    confirmación = input("Parece haber una restricción para su rol, no se pueden mostrar las tablas existentes ya que solo tiene acceso a las tablas 'tiene' y 'desea'.\n ¿Le gustaría continuar igualmente? Recuerde reiniciar la apliación tras el error. (s/n) : ")
                    if confirmación.lower() == 's':
                        try:
                            cur.execute("""
                                SELECT schemaname, tablename
                                FROM pg_catalog.pg_tables
                                WHERE schemaname = 'public';
                            """)
                            tablas = cur.fetchall()

                            print("Aquí están las tablas existentes:")
                            for tabla in tablas:
                                print(f"-{tabla[1]}")
                            
                            input_columnas = input("¿Desea ver las columnas de alguna tabla? (s/n): ")
                            if input_columnas.lower() == 's':
                                    tabla_a_ver = input("Ingrese el nombre de la tabla para ver sus columnas: ")
                                    cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_ver}';")
                                    columnas = cur.fetchall()
                                    print(f"Columnas de la tabla {tabla_a_ver}:")
                                    for columna in columnas:
                                        print(f"- {columna[0]}")
                            else:
                                print("No se han mostrado las columnas de las tablas.")

                        except psycopg2.Error as e:
                            print(f"Error al obtener la lista de tablas: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "6":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 6: ELIMINAR UNA TABLA
                        tabla_a_eliminar = input("Ingrese el nombre de la tabla que desea eliminar: ")
                        try:
                            cur.execute(sql.SQL("DROP TABLE IF EXISTS {};").format(sql.Identifier(tabla_a_eliminar)))
                            conn.commit()
                            print(f"Tabla {tabla_a_eliminar} eliminada con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al eliminar la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                    
                elif case == "7":
                    #OPCIÓN 7: VER EL CONTENIDO DE UNA TABLA
                    confirmación = input("Parece haber una restricción para su rol: ¿desea ver el contenido de las tablas 'tiene' o 'desea'? (s/n)\n[¡RECORDATORIO! ¡ESCRIBA LAS TABLAS EN MINÚSCULAS!]: ")
                    if confirmación.lower() == 's':
                        tabla_a_ver = input("Ingrese el nombre de la tabla para ver su contenido: ")
                        try:
                            #Verificamos que la tabla que se quiere consultar sea 'TIENE' o 'DESEA'
                            if tabla_a_ver in ['tiene', 'desea']:
                                cur.execute(f"SELECT * FROM {tabla_a_ver};")
                                resultados = cur.fetchall()

                                if resultados:
                                    print(f"Contenido de la tabla {tabla_a_ver}:")
                                    for fila in resultados:
                                        print(fila)
                                else:
                                    print(f"No hay registros en la tabla {tabla_a_ver}.")
                            else:
                                print(f"No tiene permisos para acceder a la tabla {tabla_a_ver}.")
                        except psycopg2.Error as e:
                            print(f"Error al obtener el contenido de la tabla: {e}")
                                            
                    else:
                        confirmación2 = input("Entendido. ¿Desea entonces ver el contenido de cualquier tabla?\nNo cuenta con los permisos para esto, por lo que deberá reiniciar la aplicación cuando aparezca el error. (s/n): ")
                        if confirmación2.lower() == 's':
                            tabla_a_ver = input("Ingrese el nombre de la tabla para ver su contenido: ")
                            try:
                                cur.execute(f"SELECT * FROM {tabla_a_ver};")
                                resultados = cur.fetchall()

                                if resultados:
                                    print(f"Contenido de la tabla {tabla_a_ver}:")
                                    for fila in resultados:
                                        print(fila)
                                else:
                                    print(f"No hay registros en la tabla {tabla_a_ver}.")
                            except psycopg2.Error as e:
                                print(f"Error al obtener el contenido de la tabla: {e}")
                        else:
                            print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "8":
                    #OPCIÓN 8: INSERTAR UN NUEVO VALOR EN UNA TABLA
                    confirmación  = input("Parece haber una restricción para su rol: ¿desea insertar un nuevo valor en la tabla 'tiene'? (s/n): ")
                    if confirmación.lower() == 's':
                        try:
                            tabla_a_insertar = input("Ingrese el nombre de la tabla en la que desea insertar un valor: ")
                            
                            #1. Obtener las columnas de la tabla seleccionada
                            cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_insertar}';")
                            columnas = cur.fetchall()
                            
                            if not columnas:
                                print(f"No se encontraron columnas para la tabla {tabla_a_insertar}.")
                                continue

                            #2. Mostrar las columnas de la tabla y pedir los valores
                            print(f"Las columnas de la tabla {tabla_a_insertar} son:")
                            columnas_nombres = [columna[0] for columna in columnas]
                            print(", ".join(columnas_nombres))

                            valores = []
                            for columna in columnas_nombres:
                                valor = input(f"Ingrese el valor para la columna '{columna}': ")
                                valores.append(valor)

                            #3. Preparar la consulta de inserción
                            consulta = f"INSERT INTO {tabla_a_insertar} ({', '.join(columnas_nombres)}) VALUES ({', '.join(['%s'] * len(valores))});"
                            cur.execute(consulta, valores)
                            conn.commit()
                            print(f"Valor insertado con éxito en la tabla {tabla_a_insertar}.")

                        except psycopg2.Error as e:
                            print(f"Error al insertar el valor en la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                
                elif case == "9":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 9: BORRAR UN VALOR DE UNA TABLA
                        try:
                            tabla_a_borrar = input("Ingrese el nombre de la tabla de la que desea borrar un valor: ")
                            if tabla_a_borrar == "desea":
                                print("No tiene permisos para borrar valores de la tabla 'desea'.")
                            else:
                                #1. Obtener las columnas que forman parte de la clave primaria para la tabla seleccionada
                                cur.execute("""
                                    SELECT kcu.column_name
                                    FROM information_schema.key_column_usage kcu
                                    JOIN information_schema.table_constraints tc
                                    ON kcu.constraint_name = tc.constraint_name
                                    WHERE tc.table_name = %s AND tc.constraint_type = 'PRIMARY KEY';
                                """, (tabla_a_borrar,))
                                columnas_clave = cur.fetchall()

                                if not columnas_clave:
                                    print(f"No se encontró una clave primaria en la tabla {tabla_a_borrar}.")
                                    continue

                                #2. Si hay una clave primaria compuesta, pedir el valor de cada columna clave
                                valores_clave = []
                                for columna in columnas_clave:
                                    valor = input(f"Ingrese el valor de la clave primaria del objeto que desea borrar en la columna '{columna[0]}': ")
                                    valores_clave.append(valor)

                                #3. Preparar la consulta de eliminación usando las columnas clave
                                condiciones = " AND ".join([f"{columna[0]} = %s" for columna in columnas_clave])
                                consulta = f"DELETE FROM {tabla_a_borrar} WHERE {condiciones};"
                                cur.execute(consulta, valores_clave)
                                conn.commit()

                                print(f"Registro con las claves {valores_clave} borrado con éxito de la tabla {tabla_a_borrar}.")
                        except psycopg2.Error as e:
                            print(f"Error al borrar el valor en la tabla: {e}")
                    else:       
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "10":
                    #OPCIÓN 10: REALIZAR CONSULTAS DE LA PRÁCTICA 2
                    confirmación = input("Parece que no cuenta con los permisos necesarios necesarios para realizar consultas,\nya que su rol solo permite acceder a las tablas 'tiene' y 'desea'.\n¿Desea intentarlo igualmente? No olvide reiniciar la aplicación cuando aparezca el error. (s/n)")
                    if confirmación.lower() == 's':
                        try:
                            menu2 = False
                            while not menu2:
                                print("\n*** MENÚ DE CONSULTAS ***")
                                print("1. Mostrar los discos que tengan más de 5 canciones")
                                print("2. Mostrar los vinilos que tiene el usuario 'Juan García Gómez'")
                                print("3. Disco con mayor duración de la colección")
                                print("4. Discos que tiene en su lista de deseos 'Juan García Gómez'")
                                print("5. Mostrar los discos publicados entre 1970 y 1972")
                                print("6. Listar los grupos que han publicado discos del género 'Electronic'")
                                print("7. Lista de discos con la duración total del mismo, editados antes del año 2000")
                                print("8. Listar las ediciones de discos deseados por Lorena Sáez Pérez y Juan García Gómez")
                                print("9. Listar los grupos con más de 5 ediciones de sus discos")
                                print("10. Lista del usuario que más discos tiene en la base de datos")
                                print("0. Salir")

                                opcion = input("Seleccione una opción (0-10): ")

                                if opcion == "1":
                                    consulta = 'SELECT DISTINCT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING COUNT(Canción.Título_Canción) > 5;'
                                    menu2 = True

                                elif opcion == "2":
                                    consulta = 'SELECT DISTINCT Tiene.Formato, Tiene.País, Tiene.Año_Edición, Tiene.Título_Disco FROM Tiene JOIN Usuario ON Tiene.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\' AND Tiene.Formato = \'Vinyl\';'
                                    menu2 = True

                                elif opcion == "3":
                                    consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING SUM(Canción.Duración) = (SELECT MAX(TotalDuración) FROM (SELECT SUM(Canción.Duración) AS TotalDuración FROM Canción JOIN Disco ON Canción.Título_Disco = Disco.Título_Disco GROUP BY Canción.Título_Disco, Disco.Año_publicación) AS DuracionesTotales);'
                                    menu2 = True

                                elif opcion == "4":
                                    consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Desea JOIN Disco ON Desea.Título_Disco = Disco.Título_Disco AND Desea.Año_publicación = Disco.Año_publicación JOIN Grupo ON Disco.Nombre_Grupo = Grupo.Nombre_Grupo JOIN Usuario ON Desea.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\';'
                                    menu2 = True

                                elif opcion == "5":
                                    consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, Ediciones.Formato, Ediciones.País, Ediciones.Año_Edición FROM Disco JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco AND Disco.Año_publicación = Ediciones.Año_publicación WHERE Disco.Año_publicación BETWEEN 1970 AND 1972 ORDER BY Disco.Año_publicación;'
                                    menu2 = True

                                elif opcion == "6":
                                    consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Géneros_Disco ON Disco.Título_Disco = Géneros_Disco.Título_Disco AND Disco.Año_publicación = Géneros_Disco.Año_publicación WHERE Géneros_Disco.Nombre_Género LIKE \'%Electronic%\';'
                                    menu2 = True

                                elif opcion == "7":
                                    consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, TO_CHAR(SUM(Canción.Duración), \'MI:SS\') AS "Duración total del disco." FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco WHERE Ediciones.Año_Edición < 2000 GROUP BY Disco.Título_Disco, Disco.Año_publicación ORDER BY Disco.Año_publicación;'
                                    menu2 = True

                                elif opcion == "8":
                                    consulta = 'SELECT DISTINCT e.Título_Disco AS  "Título del Disco", e.Año_publicación AS "Año de Publicación", e.Año_Edición AS "Año de Edición", e.País AS "País de Edición", e.Formato AS "Formato" FROM Desea d JOIN Usuario u1 ON d.Nombre_Usuario = u1.Nombre_Usuario JOIN Tiene t ON d.Título_Disco = t.Título_Disco AND d.Año_publicación = t.Año_publicación JOIN Usuario u2 ON t.Nombre_Usuario = u2.Nombre_Usuario JOIN Ediciones e ON t.Título_Disco = e.Título_Disco AND t.Año_publicación = e.Año_publicación AND t.Año_Edición = e.Año_Edición AND t.País = e.País AND t.Formato = e.Formato WHERE u1.Nombre = \'Lorena Sáez Pérez\' AND u2.Nombre = \'Juan García Gómez\';'
                                    menu2 = True

                                elif opcion == "9":
                                    consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Ediciones ON Disco.Año_publicación = Ediciones.Año_publicación AND Disco.Título_Disco = Ediciones.Título_Disco GROUP BY Grupo.Nombre_Grupo HAVING COUNT(Ediciones.Título_Disco) > 5;'
                                    menu2 = True

                                elif opcion == "10":
                                    consulta = 'SELECT Usuario.Nombre, COUNT(Tiene.Título_Disco) AS "Número de discos" FROM Usuario JOIN Tiene ON Usuario.Nombre_Usuario = Tiene.Nombre_Usuario GROUP BY Usuario.Nombre HAVING COUNT(Tiene.Título_Disco) = (SELECT MAX(ContadorDiscos) FROM (SELECT COUNT(Título_Disco) AS ContadorDiscos FROM Tiene GROUP BY Nombre_Usuario) AS DiscosMaximos);'
                                    menu2 = True

                                elif opcion == "0":
                                    print("Saliendo del programa.")
                                    menu2 = True
                                else:
                                    print("Opción no válida. Intenta de nuevo.")

                            cur.execute(consulta)
                            resultados = cur.fetchall()

                            if resultados:
                                print("Resultados de la consulta:")
                                for fila in resultados:
                                    print(fila)
                            else:
                                print("La consulta no devolvió resultados.")
                        except psycopg2.Error as e:
                            print(f"Error al realizar la consulta: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                else:
                    print("Opción no válida. Inténtalo de nuevo.")
        
        if usuario.lower() == 'invitado':
            print('Bienvenido invitado, ¿qué desea hacer para probar sus permisos?')
            salir = False
            while not salir:
                case = input("0. Salir.\n1. Crear un nuevo usuario. (NO DEBERÍA PODER HACER ESTO.) \n2. Ver los usuarios existentes. \n3. Elimina un usuario de la base de datos. (NO DEBERÍA PODER HACER ESTO.) \n4. Crear una tabla en la base de datos. (NO DEBERÍA PODER HACER ESTO.) \n5. Ver las tablas existentes. (RESTRINGIDO A LAS TABLAS 'grupo', 'disco' y 'canción'.)\n6. Eliminar una tabla. (NO DEBERÍA PODER HACER ESTO.)\n7. Ver el contenido de una tabla. (RESTRINGIDO A LAS TABLAS 'grupo', 'disco' y 'canción'.)\n8. Insertar un nuevo valor en una tabla. (NO DEBERÍA PODER HACER ESTO.)\n9. Borrar un valor de una tabla. (NO DEBERÍA PODER HACER ESTO.) \n10. Realizar consultas.\n\n")

                if case == "0":
                    salir = True
                    print("Saliendo del programa...")
                
                elif case == "1":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                        #OPCIÓN 1: CREA UN NUEVO USUARIO
                        nuevo_usuario = input("Ingrese el nombre del nuevo usuario: ")
                        nueva_contraseña = input("Ingrese la contraseña del nuevo usuario: ")
                        try:
                            cur.execute(sql.SQL("CREATE USER {} WITH PASSWORD %s;").format(sql.Identifier(nuevo_usuario)), [nueva_contraseña])
                            conn.commit()
                            print(f"Usuario {nuevo_usuario} creado con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al crear el usuario: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "2":
                    #OPCIÓN 2: VER LOS USUARIOS EXISTENTES
                    try:
                        cur.execute("SELECT rolname FROM pg_roles WHERE rolcanlogin = true;")
                        roles = cur.fetchall()

                        print("Aquí están los usuarios existentes:")
                        for role in roles:
                            print(f"- {role[0]}")

                    except psycopg2.Error as e:
                        print(f"Error al obtener la lista de usuarios: {e}")

                elif case == "3":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 3: ELIMINAR UN USUARIO
                        try:
                            usuario_a_eliminar = input("Ingrese el nombre del usuario que desea eliminar: ")
                            
                            #1. Verifica la existencia del usuario.
                            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s;", (usuario_a_eliminar,))
                            usuario_existe = cur.fetchone()

                            if not usuario_existe:
                                print(f"El usuario {usuario_a_eliminar} no existe.")
                                continue
                            
                            #2. En ese caso, elimina el usuario.
                            cur.execute(sql.SQL("DROP USER IF EXISTS {};").format(sql.Identifier(usuario_a_eliminar)))
                            conn.commit()
                            print(f"Usuario {usuario_a_eliminar} eliminado con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al eliminar el usuario: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "4":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 4: CREAR UNA TABLA
                        try:
                            Nombretabla = input("Ingrese el nombre de la tabla: ")
                            columnas = input("Ingrese las columnas y atributos (ejemplo: name TEXT NOT NULL, age INT, salary REAL): ")
                            cur.execute(sql.SQL("""
                                CREATE TABLE public.{} (
                                    id SERIAL PRIMARY KEY,
                                    {}
                                );
                            """).format(sql.Identifier(Nombretabla), sql.SQL(columnas)))
                            conn.commit()
                            print("Tabla pública creada con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al crear la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "5":
                    #OPCIÓN 5: VER LAS TABLAS DE LA BASE DE DATOS
                    confirmación = input("Parece haber una restricción para su rol, no se pueden mostrar las tablas existentes ya que solo tiene acceso a las tablas 'grupo', 'disco' y 'canción'.\n ¿Le gustaría continuar igualmente? Recuerde reiniciar la apliación tras el error. (s/n) : ")
                    if confirmación.lower() == 's':
                        try:
                            cur.execute("""
                                SELECT schemaname, tablename
                                FROM pg_catalog.pg_tables
                                WHERE schemaname = 'public';
                            """)
                            tablas = cur.fetchall()

                            print("Aquí están las tablas existentes:")
                            for tabla in tablas:
                                print(f"-{tabla[1]}")
                            
                            input_columnas = input("¿Desea ver las columnas de alguna tabla? (s/n): ")
                            if input_columnas.lower() == 's':
                                    tabla_a_ver = input("Ingrese el nombre de la tabla para ver sus columnas: ")
                                    cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_ver}';")
                                    columnas = cur.fetchall()
                                    print(f"Columnas de la tabla {tabla_a_ver}:")
                                    for columna in columnas:
                                        print(f"- {columna[0]}")
                            else:
                                print("No se han mostrado las columnas de las tablas.")

                        except psycopg2.Error as e:
                            print(f"Error al obtener la lista de tablas: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "6":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 6: ELIMINAR UNA TABLA
                        tabla_a_eliminar = input("Ingrese el nombre de la tabla que desea eliminar: ")
                        try:
                            cur.execute(sql.SQL("DROP TABLE IF EXISTS {};").format(sql.Identifier(tabla_a_eliminar)))
                            conn.commit()
                            print(f"Tabla {tabla_a_eliminar} eliminada con éxito.")
                        except psycopg2.Error as e:
                            print(f"Error al eliminar la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "7":
                    confirmación = input("Parece haber una restricción para su rol: ¿desea ver el contenido de las tablas 'grupo', 'disco' o 'canción'? (s/n)\n[¡RECORDATORIO! ¡ESCRIBA LAS TABLAS EN MINÚSCULAS!]: ")
                    if confirmación.lower() == 's':
                        #OPCIÓN 7: VER EL CONTENIDO DE UNA TABLA
                        tabla_a_ver = input("Ingrese el nombre de la tabla para ver su contenido: ")
                        try:
                            cur.execute(f"SELECT * FROM {tabla_a_ver};")
                            resultados = cur.fetchall()

                            if resultados:
                                print(f"Contenido de la tabla {tabla_a_ver}:")
                                for fila in resultados:
                                    print(fila)
                            else:
                                print(f"No hay registros en la tabla {tabla_a_ver}.")
                        except psycopg2.Error as e:
                            print(f"Error al obtener el contenido de la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "8":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 8: INSERTAR UN NUEVO VALOR EN UNA TABLA
                        try:
                            tabla_a_insertar = input("Ingrese el nombre de la tabla en la que desea insertar un valor: ")
                            
                            #1. Obtener las columnas de la tabla seleccionada
                            cur.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{tabla_a_insertar}';")
                            columnas = cur.fetchall()
                            
                            if not columnas:
                                print(f"No se encontraron columnas para la tabla {tabla_a_insertar}.")
                                continue

                            #2. Mostrar las columnas de la tabla y pedir los valores
                            print(f"Las columnas de la tabla {tabla_a_insertar} son:")
                            columnas_nombres = [columna[0] for columna in columnas]
                            print(", ".join(columnas_nombres))

                            valores = []
                            for columna in columnas_nombres:
                                valor = input(f"Ingrese el valor para la columna '{columna}': ")
                                valores.append(valor)

                            #3. Preparar la consulta de inserción
                            consulta = f"INSERT INTO {tabla_a_insertar} ({', '.join(columnas_nombres)}) VALUES ({', '.join(['%s'] * len(valores))});"
                            cur.execute(consulta, valores)
                            conn.commit()
                            print(f"Valor insertado con éxito en la tabla {tabla_a_insertar}.")

                        except psycopg2.Error as e:
                            print(f"Error al insertar el valor en la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")
                
                elif case == "9":
                    confirmación = input("No tiene acceso a este permiso, si lo intenta saltará error y tendrá que reiniciar la aplicación. ¿Desea hacerlo igualmente? (s/n): ")
                    if confirmación.lower() == 's':
                    #OPCIÓN 9: BORRAR UN VALOR DE UNA TABLA
                        try:
                            tabla_a_borrar = input("Ingrese el nombre de la tabla de la que desea borrar un valor: ")

                            #1. Obtener las columnas que forman parte de la clave primaria para la tabla seleccionada
                            cur.execute("""
                                SELECT kcu.column_name
                                FROM information_schema.key_column_usage kcu
                                JOIN information_schema.table_constraints tc
                                ON kcu.constraint_name = tc.constraint_name
                                WHERE tc.table_name = %s AND tc.constraint_type = 'PRIMARY KEY';
                            """, (tabla_a_borrar,))
                            columnas_clave = cur.fetchall()

                            if not columnas_clave:
                                print(f"No se encontró una clave primaria en la tabla {tabla_a_borrar}.")
                                continue

                            #2. Si hay una clave primaria compuesta, pedir el valor de cada columna clave
                            valores_clave = []
                            for columna in columnas_clave:
                                valor = input(f"Ingrese el valor de la clave primaria del objeto que desea borrar en la columna '{columna[0]}': ")
                                valores_clave.append(valor)

                            #3. Preparar la consulta de eliminación usando las columnas clave
                            condiciones = " AND ".join([f"{columna[0]} = %s" for columna in columnas_clave])
                            consulta = f"DELETE FROM {tabla_a_borrar} WHERE {condiciones};"
                            cur.execute(consulta, valores_clave)
                            conn.commit()

                            print(f"Registro con las claves {valores_clave} borrado con éxito de la tabla {tabla_a_borrar}.")
                        except psycopg2.Error as e:
                            print(f"Error al borrar el valor en la tabla: {e}")
                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

                elif case == "10":
                    confirmación = input("Parece que no cuenta con los permisos necesarios necesarios para realizar todas las consultas,\nya que su rol solo permite acceder a las tablas 'grupo', 'discos' y 'canciones'.\n¿Desea intentarlo igualmente? No olvide reiniciar la aplicación cuando aparezca el error. (s/n)")
                    if confirmación.lower() == 's':
                    #OPCIÓN 10: REALIZAR CONSULTAS DE LA PRÁCTICA 2
                        try:
                            menu2 = False
                            while not menu2:
                                print("\n*** MENÚ DE CONSULTAS ***")
                                print("1. Mostrar los discos que tengan más de 5 canciones (PUEDE REALIZARLA)")
                                print("2. Mostrar los vinilos que tiene el usuario 'Juan García Gómez'")
                                print("3. Disco con mayor duración de la colección (PUEDE REALIZARLA)")
                                print("4. Discos que tiene en su lista de deseos 'Juan García Gómez'")
                                print("5. Mostrar los discos publicados entre 1970 y 1972")
                                print("6. Listar los grupos que han publicado discos del género 'Electronic'")
                                print("7. Lista de discos con la duración total del mismo, editados antes del año 2000")
                                print("8. Listar las ediciones de discos deseados por Lorena Sáez Pérez y Juan García Gómez")
                                print("9. Listar los grupos con más de 5 ediciones de sus discos")
                                print("10. Lista del usuario que más discos tiene en la base de datos")
                                print("0. Salir")

                                opcion = input("Seleccione una opción (0-10): ")

                                if opcion == "1":
                                    consulta = 'SELECT DISTINCT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING COUNT(Canción.Título_Canción) > 5;'
                                    menu2 = True

                                elif opcion == "2":
                                    consulta = 'SELECT DISTINCT Tiene.Formato, Tiene.País, Tiene.Año_Edición, Tiene.Título_Disco FROM Tiene JOIN Usuario ON Tiene.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\' AND Tiene.Formato = \'Vinyl\';'
                                    menu2 = True

                                elif opcion == "3":
                                    consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación GROUP BY Disco.Título_Disco, Disco.Año_publicación HAVING SUM(Canción.Duración) = (SELECT MAX(TotalDuración) FROM (SELECT SUM(Canción.Duración) AS TotalDuración FROM Canción JOIN Disco ON Canción.Título_Disco = Disco.Título_Disco GROUP BY Canción.Título_Disco, Disco.Año_publicación) AS DuracionesTotales);'
                                    menu2 = True

                                elif opcion == "4":
                                    consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Desea JOIN Disco ON Desea.Título_Disco = Disco.Título_Disco AND Desea.Año_publicación = Disco.Año_publicación JOIN Grupo ON Disco.Nombre_Grupo = Grupo.Nombre_Grupo JOIN Usuario ON Desea.Nombre_Usuario = Usuario.Nombre_Usuario WHERE Usuario.Nombre = \'Juan García Gómez\';'
                                    menu2 = True

                                elif opcion == "5":
                                    consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, Ediciones.Formato, Ediciones.País, Ediciones.Año_Edición FROM Disco JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco AND Disco.Año_publicación = Ediciones.Año_publicación WHERE Disco.Año_publicación BETWEEN 1970 AND 1972 ORDER BY Disco.Año_publicación;'
                                    menu2 = True

                                elif opcion == "6":
                                    consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Géneros_Disco ON Disco.Título_Disco = Géneros_Disco.Título_Disco AND Disco.Año_publicación = Géneros_Disco.Año_publicación WHERE Géneros_Disco.Nombre_Género LIKE \'%Electronic%\';'
                                    menu2 = True

                                elif opcion == "7":
                                    consulta = 'SELECT Disco.Título_Disco, Disco.Año_publicación, TO_CHAR(SUM(Canción.Duración), \'MI:SS\') AS "Duración total del disco." FROM Disco JOIN Canción ON Disco.Título_Disco = Canción.Título_Disco AND Disco.Año_publicación = Canción.Año_publicación JOIN Ediciones ON Disco.Título_Disco = Ediciones.Título_Disco WHERE Ediciones.Año_Edición < 2000 GROUP BY Disco.Título_Disco, Disco.Año_publicación ORDER BY Disco.Año_publicación;'
                                    menu2 = True

                                elif opcion == "8":
                                    consulta = 'SELECT DISTINCT e.Título_Disco AS  "Título del Disco", e.Año_publicación AS "Año de Publicación", e.Año_Edición AS "Año de Edición", e.País AS "País de Edición", e.Formato AS "Formato" FROM Desea d JOIN Usuario u1 ON d.Nombre_Usuario = u1.Nombre_Usuario JOIN Tiene t ON d.Título_Disco = t.Título_Disco AND d.Año_publicación = t.Año_publicación JOIN Usuario u2 ON t.Nombre_Usuario = u2.Nombre_Usuario JOIN Ediciones e ON t.Título_Disco = e.Título_Disco AND t.Año_publicación = e.Año_publicación AND t.Año_Edición = e.Año_Edición AND t.País = e.País AND t.Formato = e.Formato WHERE u1.Nombre = \'Lorena Sáez Pérez\' AND u2.Nombre = \'Juan García Gómez\';'
                                    menu2 = True

                                elif opcion == "9":
                                    consulta = 'SELECT DISTINCT Grupo.Nombre_Grupo FROM Grupo JOIN Disco ON Grupo.Nombre_Grupo = Disco.Nombre_Grupo JOIN Ediciones ON Disco.Año_publicación = Ediciones.Año_publicación AND Disco.Título_Disco = Ediciones.Título_Disco GROUP BY Grupo.Nombre_Grupo HAVING COUNT(Ediciones.Título_Disco) > 5;'
                                    menu2 = True

                                elif opcion == "10":
                                    consulta = 'SELECT Usuario.Nombre, COUNT(Tiene.Título_Disco) AS "Número de discos" FROM Usuario JOIN Tiene ON Usuario.Nombre_Usuario = Tiene.Nombre_Usuario GROUP BY Usuario.Nombre HAVING COUNT(Tiene.Título_Disco) = (SELECT MAX(ContadorDiscos) FROM (SELECT COUNT(Título_Disco) AS ContadorDiscos FROM Tiene GROUP BY Nombre_Usuario) AS DiscosMaximos);'
                                    menu2 = True

                                elif opcion == "0":
                                    print("Saliendo del programa.")
                                    menu2 = True
                                else:
                                    print("Opción no válida. Intenta de nuevo.")

                            cur.execute(consulta)
                            resultados = cur.fetchall()

                            if resultados:
                                print("Resultados de la consulta:")
                                for fila in resultados:
                                    print(fila)
                            else:
                                print("La consulta no devolvió resultados.")
                        except psycopg2.Error as e:
                            print(f"Error al realizar la consulta: {e}")

                    else:
                        print("Operación cancelada. Disfrute de su estancia en la aplicación.")

        else:
            print(f"No hay acciones configuradas para el usuario '{usuario}'.")
        
        # Cerrar cursor y conexión
        cur.close()
        conn.close()
        print("Conexión cerrada correctamente.")

    except ExcepcionPuerto:
        print("El puerto no es válido.")
    except KeyboardInterrupt:
        print("El usuario interrumpió el programa.")
    except psycopg2.Error as e:
        print(f"Error al conectar o ejecutar las operaciones: {e}")
    finally:
        print("Programa finalizado.")

if __name__ == '__main__':
    main()

