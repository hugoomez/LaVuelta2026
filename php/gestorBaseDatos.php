<?php
/*
 * Clase GestorBaseDatos - Capa de Modelo y Persistencia (LaVuelta2026)
 * 
 * Gestiona la conexión con el servidor MySQL, la creación y mantenimiento de la
 * base de datos en Tercera Forma Normal (3FN), la importación de datos desde
 * ficheros heterogéneos (SQL, CSV, JSON y XML), la extracción web mediante scraping
 * y las consultas SQL necesarias para generar las clasificaciones oficiales de LaVuelta 2026.
 *
 * v1 - Jaime Solís Martínez 
 * v2 - B. Cristina Pelayo García-Bustelo
 */

declare(strict_types=1);
require_once 'scraper.php';

class GestorBaseDatos
{
    /* URL base que contiene las clasificaciones para usar en el scraper */
    private string $urlBaseEtapa = "https://www.lavuelta.es/es/clasificaciones/etapa-";

    /* Datos de conexión a la base de datos */
    private string $server;
    private string $username;
    private string $password;
    private string $database;

    public function __construct()
    {
        $this->server = "localhost";
        $this->username = "DBUSERSEW";
        $this->password = "DBPSWDSEW";
        $this->database = "lavuelta2026";
    }
    
    /* Establece una conexión con el servidor de bases de datos MySQL */
    private function conectarServidor(): mysqli
    {
        try {
            return new mysqli($this->server, $this->username, $this->password);
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con el servidor de base de datos: " . $e->getMessage());
        }
    }   

    /* Establece una conexión con la base de datos */
    private function conectarBaseDatos(): mysqli
    {
        try {
            $conexion = new mysqli($this->server, $this->username, $this->password, $this->database);
            $conexion->set_charset("utf8mb4"); /* Codificación de caracteres para nombres con tildes */
            return $conexion;
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con la base de datos '{$this->database}': " . $e->getMessage());
        }
    }

    /* Lee y valida el contenido de un archivo .sql ubicado en la carpeta scripts-SQL */
    private function leerScriptSQL(string $nombreScript): string
    {
        $ruta = __DIR__ . "/scripts-SQL/" . $nombreScript;

        if (!file_exists($ruta)) {
            throw new Exception("No se encuentra el archivo '$ruta'.");
        }

        $contenido = file_get_contents($ruta);
        if ($contenido === false) {
            throw new Exception("No se pudo leer el contenido de '$ruta'.");
        }

        return $contenido;
    }

    /* Ejecuta todas las sentencias de un script SQL, consumiendo cada uno de sus resultados */
    private function ejecutarScript(mysqli $conexion, string $script): void
    {
        if ($conexion->multi_query($script)) {
            do {
                $resultado = $conexion->store_result();
                if ($resultado instanceof mysqli_result) {
                    $resultado->free();
                }
            } while ($conexion->more_results() && $conexion->next_result());
        }
    }

    /* Crea la base de datos y todas sus tablas ejecutando el script SQL inicial */
    public function crearBaseDatos(): string
    {
        $conexion = null;
        try {
            $conexion = $this->conectarServidor();
            $this->ejecutarScript($conexion, $this->leerScriptSQL("crearBD-Lavuelta2026.sql"));
            return "Base de datos '{$this->database}' creada correctamente.";
        } catch (Exception $e) {
            return "Error al crear la base de datos: " . $e->getMessage();
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Elimina por completo la base de datos ejecutando el script SQL de borrado */
    public function borrarBaseDatos(): string
    {
        $conexion = null;
        try {
            $conexion = $this->conectarServidor();
            $this->ejecutarScript($conexion, $this->leerScriptSQL("borrarBD-Lavuelta2026.sql"));
            return "Base de datos '{$this->database}' borrada correctamente.";
        } catch (Exception $e) {
            return "Error al borrar la base de datos: " . $e->getMessage();
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Vacía el contenido de todas las tablas ejecutando el script SQL de reinicialización */
    public function inicializarBaseDatos(): string
    {
        $conexion = null;
        try {
            $conexion = $this->conectarServidor();
            $this->ejecutarScript($conexion, $this->leerScriptSQL("reinicializarBD-Lavuelta2026.sql"));
            return "Base de datos '{$this->database}' reinicializada.";
        } catch (Exception $e) {
            return "Error al reinicializar la base de datos: " . $e->getMessage();
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Carga la información de las 21 etapas de la carrera desde el archivo en formato CSV (etapas.csv) */
    public function cargarCSV(): string
    {
        $fichero = false;
        $conexion = null;
        $sentencia = null;
        try {
            $fichero = fopen(__DIR__ . "/etapas.csv", "r");
            if ($fichero === false) {
                throw new Exception("No se pudo abrir el archivo etapas.csv.");
            }

            $conexion = $this->conectarBaseDatos();
            $sentencia = $conexion->prepare($this->leerScriptSQL("insertarEtapa.sql"));

            $primera = true;
            $insertadas = 0;
            while (($fila = fgetcsv($fichero, 0, ";")) !== false) {
                if ($primera) {
                    $primera = false;
                    continue;
                }
                $etapa = (int) $fila[0];
                $fecha = trim($fila[1]);
                $salida = trim($fila[2]);
                $llegada = trim($fila[3]);
                $kilometros = floatval($fila[4]);

                $sentencia->bind_param("isssd", $etapa, $fecha, $salida, $llegada, $kilometros);
                $sentencia->execute();
                $insertadas++;
            }

            return "Se han cargado $insertadas etapas desde etapas.csv.";
        } catch (Exception $e) {
            return "Error al cargar las etapas (CSV): " . $e->getMessage();
        } finally {
            if ($fichero !== false) {
                fclose($fichero);
            }
            if ($sentencia !== null) {
                $sentencia->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Carga los equipos y sus corredores desde el archivo en formato JSON (lavuelta.json) */
    public function cargarJSON(): string
    {
        $conexion = null;
        $sentenciaEquipo = null;
        $sentenciaCorredor = null;
        try {
            $contenido = file_get_contents(__DIR__ . "/../js/recursos/lavuelta.json");
            $datos = json_decode($contenido, true);
            if ($datos === null) {
                throw new Exception("No se pudo leer el archivo lavuelta.json.");
            }

            $conexion = $this->conectarBaseDatos();
            $sentenciaEquipo = $conexion->prepare($this->leerScriptSQL("insertarEquipo.sql"));
            $sentenciaCorredor = $conexion->prepare($this->leerScriptSQL("insertarCorredor.sql"));

            $numEquipos = 0;
            $numCorredores = 0;

            foreach ($datos["equipos"] as $indice => $equipo) {
                $idEquipo = $indice + 1;
                $codigoUci = $equipo["codigo_uci"];
                $nombreEquipo = $equipo["nombre"];
                $sentenciaEquipo->bind_param("iss", $idEquipo, $codigoUci, $nombreEquipo);
                $sentenciaEquipo->execute();
                $numEquipos++;

                foreach ($equipo["corredores"] as $corredor) {
                    $dorsal = (int) $corredor["dorsal"];
                    $nombre = $corredor["nombre"] . " " . $corredor["apellidos"];
                    $nacionalidad = $corredor["nacionalidad_codigo"];
                    $sentenciaCorredor->bind_param("issi", $dorsal, $nombre, $nacionalidad, $idEquipo);
                    $sentenciaCorredor->execute();
                    $numCorredores++;
                }
            }

            return "Se han cargado $numEquipos equipos y $numCorredores corredores desde lavuelta.json.";
        } catch (Exception $e) {
            return "Error al cargar los equipos y corredores (JSON): " . $e->getMessage();
        } finally {
            if ($sentenciaEquipo !== null) {
                $sentenciaEquipo->close();
            }
            if ($sentenciaCorredor !== null) {
                $sentenciaCorredor->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Carga los abandonos de la carrera desde el archivo en formato XML (abandonos.xml) */
    public function cargarXML(): string
    {
        $conexion = null;
        $sentencia = null;
        try {
            $contenido = file_get_contents(__DIR__ . "/abandonos.xml");
            if ($contenido === false) {
                throw new Exception("No se pudo leer el archivo abandonos.xml.");
            }
            $xml = new SimpleXMLElement($contenido);

            $conexion = $this->conectarBaseDatos();
            $sentencia = $conexion->prepare($this->leerScriptSQL("insertarAbandono.sql"));

            $insertados = 0;
            foreach ($xml->etapa as $etapa) {
                $numEtapa = (int) $etapa["numero"];
                foreach ($etapa->abandono as $abandono) {
                    $dorsal = (int) $abandono["dorsal"];
                    $motivo = trim((string) $abandono);
                    $sentencia->bind_param("iis", $dorsal, $numEtapa, $motivo);
                    $sentencia->execute();
                    $insertados++;
                }
            }

            return "Se han cargado $insertados abandonos desde abandonos.xml.";
        } catch (Exception $e) {
            return "Error al cargar los abandonos (XML): " . $e->getMessage();
        } finally {
            if ($sentencia !== null) {
                $sentencia->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Vacía las clasificaciones previas y carga desde la etapa 1 hasta la etapa indicada */
    public function obtenerClasificacionEtapas(int $etapa): string
    {
        set_time_limit(0);

        $conexion = null;
        $sentencia = null;
        try {
            $conexion = $this->conectarBaseDatos();
            $conexion->query($this->leerScriptSQL("vaciarClasificacionEtapa.sql"));
            $sentencia = $conexion->prepare($this->leerScriptSQL("insertarClasificacionEtapa.sql"));

            for ($numEtapa = 1; $numEtapa <= $etapa; $numEtapa++) {
                $tiempoGanador = 0;
                $corredores = $this->descargarDatosEtapa($numEtapa);

                foreach ($corredores as $corredor) {
                    // se saltan las filas sin puesto o sin dorsal
                    if (!is_numeric($corredor->puesto) || !is_numeric($corredor->dorsal)) {
                        continue;
                    }

                    $dorsal = (int) $corredor->dorsal;
                    $posicion = (int) $corredor->puesto;
                    $tiempo = $this->tiempoEnSegundos($corredor->tiempo);
                    // si no hay tiempo, sumar la diferencia al primero
                    if ($tiempo === 0) {
                        $tiempo = $tiempoGanador + $this->tiempoEnSegundos($corredor->diferencia);
                    }
                    if ($tiempoGanador === 0) {
                        $tiempoGanador = $tiempo;
                    }
                    $bonificacion = $this->tiempoEnSegundos($corredor->bonificacion);
                    $penalizacion = $this->tiempoEnSegundos($corredor->penalizacion);

                    $sentencia->bind_param("iiiiii", $numEtapa, $dorsal, $posicion, $tiempo, $bonificacion, $penalizacion);
                    try {
                        $sentencia->execute();
                    } catch (mysqli_sql_exception $e) {
                        // algunos dorsales no estan
                    }
                }
            }

            return "Clasificaciones cargadas correctamente";
        } catch (Exception $e) {
            return "Error al obtener las clasificaciones de las etapas: " . $e->getMessage();
        } finally {
            if ($sentencia !== null) {
                $sentencia->close();
            }
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Devuelve los corredores de una etapa: la 21 se lee de etapa21.csv y las demás de la web con el scraper */
    private function descargarDatosEtapa(int $numEtapa): array
    {
        if ($numEtapa != 21) {
            $scraper = new ScraperVuelta($this->urlBaseEtapa . $numEtapa);
            return $scraper->procesar();
        }

        // la etapa 21 no esta en la web, se lee del csv
        $corredores = [];
        $fichero = fopen(__DIR__ . "/etapa21.csv", "r");
        if ($fichero === false) {
            throw new Exception("No se pudo abrir el archivo etapa21.csv.");
        }
        try {
            $primera = true;
            while (($fila = fgetcsv($fichero, 0, ";")) !== false) {
                if ($primera) {
                    $primera = false;
                    continue;
                }
                $corredores[] = new Corredor(trim($fila[0]), trim($fila[1]), trim($fila[2]), trim($fila[3]),
                                             trim($fila[4]), trim($fila[5]), trim($fila[6]), trim($fila[7]));
            }
        } finally {
            fclose($fichero);
        }
        return $corredores;
    }

    /* Obtiene la última etapa cargada y devuelve los datos de todas las clasificaciones */
    public function obtenerDatosClasificaciones(): array
    {
        $conexion = null;
        try {
            $conexion = $this->conectarBaseDatos();

            $resultado = $conexion->query($this->leerScriptSQL("consultarUltimaEtapa.sql"));
            $fila = $resultado->fetch_assoc();
            $ultimaEtapa = (int) ($fila["ultima"] ?? 0);

            $datos = ['etapaActual' => $ultimaEtapa, 'infoEtapa' => '', 'etapa' => [], 'general' => [], 'equipos' => []];

            if ($ultimaEtapa > 0) {
                $datos['infoEtapa'] = $this->obtenerInfoEtapa($conexion, $ultimaEtapa);
                $datos['etapa'] = $this->obtenerClasificacionEtapaIndividual($conexion, $ultimaEtapa);
                $datos['general'] = $this->obtenerClasificacionGeneral($conexion, $ultimaEtapa);
                $datos['equipos'] = $this->obtenerClasificacionEquipos($conexion, $ultimaEtapa);
            }

            return $datos;
        } finally {
            if ($conexion !== null) {
                $conexion->close();
            }
        }
    }

    /* Devuelve el texto "Salida > Llegada – dd/mm/aaaa" de una etapa */
    private function obtenerInfoEtapa(mysqli $conexion, int $etapa): string
    {
        $sentencia = $conexion->prepare($this->leerScriptSQL("consultarInfoEtapa.sql"));
        $sentencia->bind_param("i", $etapa);
        $sentencia->execute();
        $fila = $sentencia->get_result()->fetch_assoc();
        $sentencia->close();

        if ($fila === null) {
            return "";
        }

        $fecha = date("d/m/Y", strtotime($fila["fecha"]));
        return $fila["salida"] . " > " . $fila["llegada"] . " – " . $fecha;
    }

    /* Clasificación individual de una etapa */
    private function obtenerClasificacionEtapaIndividual(mysqli $conexion, int $etapa): array
    {
        $sentencia = $conexion->prepare($this->leerScriptSQL("consultarClasificacionEtapaIndividual.sql"));
        $sentencia->bind_param("i", $etapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        $clasificacion = [];
        while ($fila = $resultado->fetch_assoc()) {
            $clasificacion[] = $fila;
        }
        $sentencia->close();
        return $clasificacion;
    }

    /* Clasificación general individual acumulada hasta una etapa */
    private function obtenerClasificacionGeneral(mysqli $conexion, int $hastaEtapa): array
    {
        $sentencia = $conexion->prepare($this->leerScriptSQL("consultarClasificacionGeneral.sql"));
        $sentencia->bind_param("ii", $hastaEtapa, $hastaEtapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        $clasificacion = [];
        $posicion = 1;
        while ($fila = $resultado->fetch_assoc()) {
            $clasificacion[] = ['posicion' => $posicion, 'dorsal' => $fila["dorsal"], 'ciclista' => $fila["ciclista"],
                'nacionalidad' => $fila["nacionalidad"], 'equipo' => $fila["equipo"], 'tiempo' => $this->formatearTiempo((int) $fila["total_segundos"])];
            $posicion++;
        }
        $sentencia->close();
        return $clasificacion;
    }

    /* Clasificación general por equipos hasta una etapa (suma de los 3 mejores tiempos de cada etapa) */
    private function obtenerClasificacionEquipos(mysqli $conexion, int $hastaEtapa): array
    {
        $sentencia = $conexion->prepare($this->leerScriptSQL("consultarClasificacionEquipos.sql"));
        $sentencia->bind_param("i", $hastaEtapa);
        $sentencia->execute();
        $resultado = $sentencia->get_result();

        // tiempos agrupados por equipo y etapa
        $equipos = [];
        $tiemposPorEquipo = [];
        while ($fila = $resultado->fetch_assoc()) {
            $idEquipo = (int) $fila["id_equipo"];
            $equipos[$idEquipo] = ['codigo_uci' => $fila["codigo_uci"], 'equipo' => $fila["equipo"]];
            $tiemposPorEquipo[$idEquipo][(int) $fila["etapa"]][] = (int) $fila["tiempo_segundos"];
        }
        $sentencia->close();

        // suma de los 3 mejores tiempos de cada etapa
        $totales = [];
        foreach ($tiemposPorEquipo as $idEquipo => $tiemposPorEtapa) {
            $total = 0;
            foreach ($tiemposPorEtapa as $tiempos) {
                sort($tiempos);
                $contador = 0;
                foreach ($tiempos as $t) {
                    if ($contador < 3) {
                        $total += $t;
                        $contador++;
                    }
                }
            }
            $totales[$idEquipo] = $total;
        }
        asort($totales);

        $clasificacion = [];
        $posicion = 1;
        foreach ($totales as $idEquipo => $total) {
            $clasificacion[] = ['posicion' => (string) $posicion++, 'codigo_uci' => $equipos[$idEquipo]['codigo_uci'],
                'equipo' => $equipos[$idEquipo]['equipo'], 'tiempo' => $this->formatearTiempo($total)];
        }
        return $clasificacion;
    }

    /* Convierte segundos a formato hh:mm:ss */
    private function formatearTiempo(int $segundos): string
    {
        $horas = (int) floor($segundos / 3600);
        $minutos = (int) ($segundos % 3600 / 60);
        return sprintf("%02d:%02d:%02d", $horas, $minutos, $segundos % 60);
    }

    /* Convierte cadenas de tiempo ("04h 58' 01''", "B : 10''") a segundos enteros */
    private function tiempoEnSegundos(string $tiempo): int
    {
        $tiempo = trim($tiempo);
        if ($tiempo == "" || $tiempo == "-") {
            return 0;
        }

        // bonificaciones y penalizaciones: "B : 10''", "P : 20''"
        if (strpos($tiempo, ":") !== false) {
            $tiempo = explode(":", $tiempo)[1];
        }
        // diferencias: "+ 00h 05' 49''"
        $tiempo = trim(str_replace("+", "", $tiempo));

        $segundos = 0;
        if (strpos($tiempo, "h") !== false) {
            $h = explode("h", $tiempo);
            $segundos += (int) trim($h[0]) * 3600;
            $tiempo = trim($h[1]);
        }
        if (strpos($tiempo, "''") !== false) {
            $tiempo = trim(str_replace("''", "", $tiempo));
            $m = explode("'", $tiempo);
            if (count($m) == 2) {
                $segundos += (int) trim($m[0]) * 60;
                $segundos += (int) trim($m[1]);
            } else {
                $segundos += (int) trim($m[0]);
            }
        } elseif (strpos($tiempo, "'") !== false) {
            $m = explode("'", $tiempo);
            $segundos += (int) trim($m[0]) * 60;
        } else {
            $segundos += (int) $tiempo;
        }

        return $segundos;
    }

} // Fin de la clase GestorBaseDatos
