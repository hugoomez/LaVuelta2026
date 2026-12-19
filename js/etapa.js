"use strict";

class Etapa {
    constructor() {
        this.xml = null;
        this.entrada = document.querySelector("#archivoXML");
        this.entrada.addEventListener("change", this.cargarArchivo.bind(this));
    }

    cargarArchivo(event) {
        const archivo = event.target.files[0];

        if (archivo && archivo.name.toLowerCase().endsWith(".xml")) {
            const lector = new FileReader();
            lector.onload = () => {
                this.xml = lector.result;
                this.procesarXML();
            };
            lector.readAsText(archivo);
        } else {
            console.error("El archivo seleccionado no es un archivo XML válido");
        }
    }

    procesarXML() {
        this.datos = $($.parseXML(this.xml));

        this.actualizarTitulo();
        this.generarInformacionGeneral();
        this.generarClasificaciones();
        this.generarMultimedia();
        this.generarAltimetria();

        const cargadorKML = new CargadorKML("xml/etapa.kml");
        cargadorKML.leerArchivoKML();

        this.limpiarSelector();
    }

    actualizarTitulo() {
        const numero = this.datos.find("numero").text();
        const salida = this.datos.find("lugarSalida").text();
        const meta = this.datos.find("lugarLlegada").text();
        const fecha = new Date(this.datos.find("fecha").text())
            .toLocaleDateString("es-ES", { day: "2-digit", month: "2-digit", year: "numeric" });

        $("main > h2").text("Etapa " + numero + ": " + salida + " a " + meta + " (" + fecha + ")");
    }

    generarInformacionGeneral() {
        const longitud = this.datos.find("longitud");
        const desnivel = this.datos.find("desnivel");

        const seccion = $("<section></section>");
        const lista = $("<ul></ul>")
            .append($("<li></li>").text("Longitud: " + longitud.text() + " " + longitud.attr("unidad")))
            .append($("<li></li>").text("Desnivel: " + desnivel.text() + " " + desnivel.attr("unidad")))
            .append($("<li></li>").text("Coordenadas de la salida: " + this.formatearCoordenadas(this.datos.find("coordenadasSalida"))))
            .append($("<li></li>").text("Coordenadas de la meta: " + this.formatearCoordenadas(this.datos.find("coordenadasLlegada"))))
            .append($("<li></li>").text("Tiempo del ganador: " + this.formatearDuracion(this.datos.find("tiempoGanador").text())));

        const referencias = $("<ul></ul>");
        this.datos.find("referencias").children().each((indice, referencia) => {
            const url = $(referencia).text();
            const enlace = $("<a></a>")
                .attr("href", url)
                .attr("target", "_blank")
                .text(decodeURIComponent(url));
            referencias.append($("<li></li>").append(enlace));
        });

        seccion.append($("<h3></h3>").text("Datos"))
            .append(lista)
            .append($("<h4></h4>").text("Referencias"))
            .append(referencias);
        $("main").append(seccion);
    }

    generarClasificaciones() {
        const clasificaciones = [
            { titulo: "Clasificación de la etapa", elemento: "clasificacionEtapa" },
            { titulo: "Clasificación general", elemento: "clasificacionGeneral" },
            { titulo: "Clasificación general por equipos", elemento: "clasificacionEquipos" }
        ];

        const seccion = $("<section></section>");
        seccion.append($("<h3></h3>").text("Clasificaciones"));

        clasificaciones.forEach(clasificacion => {
            const lista = $("<ol></ol>");
            this.datos.find(clasificacion.elemento).children().each((indice, puesto) => {
                const diferencia = $(puesto).attr("diferencia");
                const texto = $(puesto).text() + (diferencia ? " (+" + this.formatearDuracion(diferencia) + ")" : "");
                lista.append($("<li></li>").text(texto));
            });
            seccion.append($("<h4></h4>").text(clasificacion.titulo)).append(lista);
        });

        $("main").append(seccion);
    }

    generarMultimedia() {
        const seccion = $("<section></section>");
        seccion.append($("<h3></h3>").text("Multimedia"));

        this.datos.find("galeriaFotos").children().each((indice, foto) => {
            const ruta = $(foto).text();
            seccion.append($("<img>")
                .attr("src", ruta)
                .attr("alt", "Fotografía de la etapa: " + this.nombreArchivo(ruta)));
        });

        this.datos.find("galeriaVideos").children().each((indice, video) => {
            const ruta = $(video).text();
            const enlace = $("<a></a>").attr("href", ruta).text("Descarga el vídeo");
            seccion.append($("<video></video>")
                .attr("controls", "controls")
                .attr("preload", "metadata")
                .attr("title", "Vídeo de la etapa: " + this.nombreArchivo(ruta))
                .append($("<source>").attr("src", ruta).attr("type", "video/" + this.extensionArchivo(ruta)))
                .append($("<p></p>").text("Tu navegador no soporta vídeo HTML5. ").append(enlace)));
        });

        this.datos.find("galeriaSonidos").children().each((indice, sonido) => {
            const ruta = $(sonido).text();
            seccion.append($("<audio></audio>")
                .attr("controls", "controls")
                .attr("title", "Audio de la etapa: " + this.nombreArchivo(ruta))
                .append($("<source>").attr("src", ruta).attr("type", "audio/mpeg")));
        });

        $("main").append(seccion);
    }

    generarAltimetria() {
        const seccion = $("<section></section>");
        const imagen = $("<img>")
            .attr("src", "xml/altimetria.svg")
            .attr("alt", "Gráfico de la altimetría de la etapa")
            .attr("width", "640")
            .attr("height", "320");

        seccion.append($("<h3></h3>").text("Altimetría")).append(imagen);
        $("main").append(seccion);
    }

    limpiarSelector() {
        $("main > label[for='archivoXML']").remove();
        $("#archivoXML").remove();
    }

    formatearCoordenadas(coordenadas) {
        return "latitud " + coordenadas.find("latitudGeo").text() +
            ", longitud " + coordenadas.find("longitudGeo").text() +
            ", altitud " + coordenadas.find("altitud").text() + " m";
    }

    formatearDuracion(duracion) {
        const partes = duracion.match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/);
        const unidades = [" h", " min", " s"];
        return unidades
            .map((unidad, indice) => partes[indice + 1] ? partes[indice + 1] + unidad : "")
            .filter(texto => texto !== "")
            .join(" ");
    }

    nombreArchivo(ruta) {
        return ruta.split("/").pop().split(".")[0]
            .replace(/([a-z])([A-Z0-9])/g, "$1 $2");
    }

    extensionArchivo(ruta) {
        return ruta.split(".").pop().toLowerCase();
    }
}

class CargadorKML {
    constructor(ruta_kml) {
        this.ruta_kml = ruta_kml;
        this.xml = null;
        this.puntos_kml = [];
        this.salida = null;
    }

    leerArchivoKML() {
        fetch(this.ruta_kml)
            .then(respuesta => {
                if (!respuesta.ok) throw new Error("No se ha podido leer el archivo " + this.ruta_kml);
                return respuesta.text();
            })
            .then(texto => {
                this.xml = texto;
                this.procesarArchivoKML();
                this.insertarCapaKML();
            })
            .catch(error => console.error("Error al cargar el archivo KML: " + error.message));
    }

    procesarArchivoKML() {
        const kml = new DOMParser().parseFromString(this.xml, "application/xml");
        const aPunto = coordenada => {
            const [longitud, latitud] = coordenada.split(",").map(Number);
            return [latitud, longitud];
        };

        const recorrido = kml.querySelector("LineString > coordinates").textContent.trim();
        this.puntos_kml = recorrido.split(/\s+/).map(aPunto);

        const salida = kml.querySelector("Placemark > Point > coordinates").textContent.trim();
        this.salida = aPunto(salida);
    }

    insertarCapaKML() {
        const seccion = document.createElement("section");
        const encabezado = document.createElement("h3");
        encabezado.textContent = "Mapa dinámico";
        const contenedor = document.createElement("div");

        seccion.appendChild(encabezado);
        seccion.appendChild(contenedor);
        document.querySelector("main").appendChild(seccion);

        const mapa = L.map(contenedor);
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            maxZoom: 19,
            attribution: "&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a>"
        }).addTo(mapa);

        L.marker(this.salida).addTo(mapa).bindPopup("Salida de la etapa");
        const recorrido = L.polyline(this.puntos_kml, { color: "red", weight: 4 }).addTo(mapa);
        mapa.fitBounds(recorrido.getBounds());
    }
}

const etapa = new Etapa();
