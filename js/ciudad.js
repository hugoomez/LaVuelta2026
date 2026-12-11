"use strict";

class Ciudad {
    constructor(nombre, pais, gentilicio) {
        this.nombre = nombre;
        this.pais = pais;
        this.gentilicio = gentilicio;
        this.poblacion = 0;
        this.coordenadas = { latitud: 0, longitud: 0 };
    }

    rellenarAtributos() {
        this.poblacion = 3000;
        this.coordenadas = { latitud: 40.2167, longitud: -0.1 };
    }

    getCiudad() {
        return String(this.nombre);
    }

    getPais() {
        return String(this.pais);
    }

    getInformacionSecundaria() {
        return "<ul>" +
            "<li>Gentilicio: " + this.gentilicio + "</li>" +
            "<li>Población: " + this.poblacion + " habitantes</li>" +
            "</ul>";
    }

    escribeCoordenadas() {
        const seccion = document.querySelector("section");
        const parrafo = document.createElement("p");
        parrafo.textContent = "Coordenadas del punto central de " + this.nombre +
            ": latitud " + this.coordenadas.latitud +
            ", longitud " + this.coordenadas.longitud;
        seccion.appendChild(parrafo);
    }

    getMeteorologia() {
        const apikey = "7725cd04cc2298bb1bde250423708ecc";
        const url = "https://api.openweathermap.org/data/2.5/weather";

        return $.ajax({
            dataType: "xml",
            url: url,
            method: "GET",
            data: {
                lat: this.coordenadas.latitud,
                lon: this.coordenadas.longitud,
                mode: "xml",
                units: "metric",
                lang: "es",
                appid: apikey
            }
        });
    }

    procesarXML(xml) {
        const datos = $(xml);
        const formatoHora = { hour: "2-digit", minute: "2-digit" };

        this.meteorologia = {
            temperatura: datos.find("temperature").attr("value"),
            sensacionTermica: datos.find("feels_like").attr("value"),
            humedad: datos.find("humidity").attr("value"),
            presion: datos.find("pressure").attr("value"),
            velocidadViento: datos.find("wind > speed").attr("value"),
            direccionViento: datos.find("wind > direction").attr("code"),
            gradosViento: datos.find("wind > direction").attr("value"),
            salidaSol: new Date(datos.find("city > sun").attr("rise") + "Z").toLocaleTimeString("es-ES", formatoHora),
            puestaSol: new Date(datos.find("city > sun").attr("set") + "Z").toLocaleTimeString("es-ES", formatoHora),
            icono: datos.find("weather").attr("icon"),
            descripcion: datos.find("weather").attr("value")
        };
    }

    mostrarMeteorologia() {
        const fecha = new Date().toLocaleDateString("es-ES", { day: "2-digit", month: "2-digit", year: "numeric" });
        const tiempo = this.meteorologia;

        const seccion = $("<section></section>");
        const encabezado = $("<h3></h3>").text("El tiempo meteorológico hoy (" + fecha + ")");
        const icono = $("<img>")
            .attr("src", "https://openweathermap.org/img/wn/" + tiempo.icono + "@2x.png")
            .attr("alt", "Icono del tiempo: " + tiempo.descripcion)
            .attr("width", "100")
            .attr("height", "100");
        const lista = $("<ul></ul>")
            .append($("<li></li>").text("Temperatura: " + tiempo.temperatura + " °C"))
            .append($("<li></li>").text("Sensación térmica: " + tiempo.sensacionTermica + " °C"))
            .append($("<li></li>").text("Humedad: " + tiempo.humedad + " %"))
            .append($("<li></li>").text("Presión atmosférica: " + tiempo.presion + " hPa"))
            .append($("<li></li>").text("Velocidad del viento: " + tiempo.velocidadViento + " m/s"))
            .append($("<li></li>").text("Dirección del viento: " + tiempo.direccionViento + " (" + tiempo.gradosViento + "°)"))
            .append($("<li></li>").text("Salida del sol: " + tiempo.salidaSol))
            .append($("<li></li>").text("Puesta del sol: " + tiempo.puestaSol));

        seccion.append(encabezado).append(icono).append(lista);
        $("main").append(seccion);
    }
}

const ciudad = new Ciudad("Vall d'Alba", "España", "vallalbino");
ciudad.rellenarAtributos();

const seccion = document.createElement("section");
const encabezado = document.createElement("h3");
encabezado.textContent = ciudad.getCiudad() + " (" + ciudad.getPais() + ")";
seccion.appendChild(encabezado);
seccion.insertAdjacentHTML("beforeend", ciudad.getInformacionSecundaria());

document.querySelector("main h2").insertAdjacentElement("afterend", seccion);

ciudad.escribeCoordenadas();

ciudad.getMeteorologia().done((xml) => {
    ciudad.procesarXML(xml);
    ciudad.mostrarMeteorologia();
});
