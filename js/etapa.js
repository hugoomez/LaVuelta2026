"use strict";

class Etapa {
    constructor() {
        this.xml = null;
        this.entrada = document.querySelector("#archivoXML");
        const self = this;
        this.entrada.addEventListener("change", function (e) { self.cargarArchivo(e); });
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

        const salida = this.formatearCoordenadas(this.datos.find("coordenadasSalida"));
        const meta = this.formatearCoordenadas(this.datos.find("coordenadasLlegada"));
        const tiempo = this.formatearDuracion(this.datos.find("tiempoGanador").text());

        const seccion = $("<section></section>");
        const lista = $("<ul></ul>");
        lista.append("<li>Longitud: " + longitud.text() + " " + longitud.attr("unidad") + "</li>");
        lista.append("<li>Desnivel: " + desnivel.text() + " " + desnivel.attr("unidad") + "</li>");
        lista.append("<li>Coordenadas de la salida: " + salida + "</li>");
        lista.append("<li>Coordenadas de la meta: " + meta + "</li>");
        lista.append("<li>Tiempo del ganador: " + tiempo + "</li>");

        const referencias = $("<ul></ul>");
        this.datos.find("referencias").children().each((indice, referencia) => {
            const url = $(referencia).text();
            const enlace = $("<a></a>")
                .attr("href", url)
                .attr("target", "_blank")
                .text(url);
            referencias.append($("<li></li>").append(enlace));
        });

        seccion.append($("<h3></h3>").text("Datos"))
            .append(lista)
            .append($("<h4></h4>").text("Referencias"))
            .append(referencias);
        $("main").append(seccion);
    }

    generarClasificaciones() {
        const seccion = $("<section></section>");
        seccion.append($("<h3></h3>").text("Clasificaciones"));

        const listaEtapa = $("<ol></ol>");
        this.datos.find("clasificacionEtapa").children().each((indice, puesto) => {
            const diferencia = $(puesto).attr("diferencia");
            let texto = $(puesto).text();
            if (diferencia) {
                texto = texto + " (+" + this.formatearDuracion(diferencia) + ")";
            }
            listaEtapa.append($("<li></li>").text(texto));
        });
        seccion.append($("<h4></h4>").text("Clasificación de la etapa"));
        seccion.append(listaEtapa);

        const listaGeneral = $("<ol></ol>");
        this.datos.find("clasificacionGeneral").children().each((indice, puesto) => {
            const diferencia = $(puesto).attr("diferencia");
            let texto = $(puesto).text();
            if (diferencia) {
                texto = texto + " (+" + this.formatearDuracion(diferencia) + ")";
            }
            listaGeneral.append($("<li></li>").text(texto));
        });
        seccion.append($("<h4></h4>").text("Clasificación general"));
        seccion.append(listaGeneral);

        const listaEquipos = $("<ol></ol>");
        this.datos.find("clasificacionEquipos").children().each((indice, puesto) => {
            const diferencia = $(puesto).attr("diferencia");
            let texto = $(puesto).text();
            if (diferencia) {
                texto = texto + " (+" + this.formatearDuracion(diferencia) + ")";
            }
            listaEquipos.append($("<li></li>").text(texto));
        });
        seccion.append($("<h4></h4>").text("Clasificación general por equipos"));
        seccion.append(listaEquipos);

        $("main").append(seccion);
    }

    generarMultimedia() {
        const seccion = $("<section></section>");
        seccion.append($("<h3></h3>").text("Multimedia"));

        this.datos.find("galeriaFotos").children().each((indice, foto) => {
            const ruta = $(foto).text();
            seccion.append($("<img />")
                .attr("src", ruta)
                .attr("alt", "Fotografía de la etapa: " + this.nombreArchivo(ruta)));
        });

        this.datos.find("galeriaVideos").children().each((indice, video) => {
            const ruta = $(video).text();
            seccion.append($("<video></video>")
                .attr("controls", "controls")
                .attr("preload", "metadata")
                .attr("title", "Vídeo de la etapa: " + this.nombreArchivo(ruta))
                .append($("<source />").attr("src", ruta).attr("type", "video/mp4"))
                .append("Tu navegador no soporta vídeo"));
        });

        this.datos.find("galeriaSonidos").children().each((indice, sonido) => {
            const ruta = $(sonido).text();
            seccion.append($("<audio></audio>")
                .attr("controls", "controls")
                .attr("title", "Audio de la etapa: " + this.nombreArchivo(ruta))
                .append($("<source />").attr("src", ruta).attr("type", "audio/mpeg")));
        });

        $("main").append(seccion);
    }

    generarAltimetria() {
        const seccion = $("<section></section>");
        const imagen = $("<img />")
            .attr("src", "xml/altimetria.svg")
            .attr("alt", "Gráfico de la altimetría de la etapa")
            .attr("width", "640")
            .attr("height", "384");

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

    // formatear la duracion
    formatearDuracion(duracion) {
        return duracion.replace("PT", "")
            .replace("H", " h ")
            .replace("M", " min ")
            .replace("S", " s")
            .trim();
    }

    nombreArchivo(ruta) {
        const archivo = ruta.split("/").pop();
        return archivo.split(".")[0];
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
        const recorrido = kml.querySelector("LineString > coordinates").textContent.trim();
        const coordenadas = recorrido.split(/\s+/);
        for (let i = 0; i < coordenadas.length; i++) {
            const partes = coordenadas[i].split(",");
            const lat = parseFloat(partes[1]);  // en kml va al reves
            const lon = parseFloat(partes[0]);
            this.puntos_kml.push([lat, lon]);
        }

        const salida = kml.querySelector("Placemark > Point > coordinates").textContent.trim().split(",");
        this.salida = [parseFloat(salida[1]), parseFloat(salida[0])];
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
        L.polyline(this.puntos_kml, { color: "red", weight: 4 }).addTo(mapa);
        mapa.setView(this.salida, 9);
    }
}

const etapa = new Etapa();
