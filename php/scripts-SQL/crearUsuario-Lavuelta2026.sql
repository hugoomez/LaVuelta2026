-- Base de datos LaVuelta2026
-- Crea el usuario de conexión a la base de datos con privilegios globales
-- Ejecutar como root: mysql -u root < crearUsuario-Lavuelta2026.sql
CREATE USER IF NOT EXISTS 'DBUSERSEW'@'localhost' IDENTIFIED BY 'DBPSWDSEW';

GRANT ALL PRIVILEGES ON *.* TO 'DBUSERSEW'@'localhost' WITH GRANT OPTION;

FLUSH PRIVILEGES;
