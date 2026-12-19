"use strict";

class Ciclista {
    constructor(dorsal, nombre, apellidos, fechaNacimiento, nacionalidad, nacionalidadCodigo) {
        this.dorsal = dorsal;
        this.nombre = nombre;
        this.apellidos = apellidos;
        this.fechaNacimiento = fechaNacimiento;
        this.nacionalidad = nacionalidad;
        this.nacionalidadCodigo = nacionalidadCodigo;
    }

    getNombreCompleto() {
        return this.nombre + " – " + this.apellidos;
    }

    getDorsal() {
        return Number(this.dorsal);
    }

    getInformacionAdicional() {
        return this.fechaNacimiento + ", " + this.nacionalidad;
    }
}

class Equipo {
    constructor(nombre, codigoUCI, pais) {
        this.nombre = nombre;
        this.codigoUCI = codigoUCI;
        this.pais = pais;
        this.gerente = "";
        this.categoria = "";
        this.paginaWeb = "";
        this.alineacion = [];
    }

    rellenarAtributos() {
        this.gerente = "Jonathan Mc Carty";
        this.categoria = "UCI WorldTeam";
        this.paginaWeb = "https://www.lavuelta.es/es/equipo/NSN/nsn-cycling-team";
    }

    datosBasicos() {
        return this.nombre + " (" + this.codigoUCI + ")";
    }

    getPais() {
        return String(this.pais);
    }

    getInformacionSecundaria() {
        return "<ul>" +
            "<li>Director: " + this.gerente + "</li>" +
            "<li>Categoría: " + this.categoria + "</li>" +
            "</ul>";
    }

    getPaginaWeb() {
        const seccion = document.querySelector("section");
        const parrafo = document.createElement("p");
        const enlace = document.createElement("a");
        enlace.href = this.paginaWeb;
        enlace.textContent = "Ficha del equipo en la web oficial de La Vuelta";
        parrafo.appendChild(enlace);
        seccion.appendChild(parrafo);
    }

    async leerEquipo() {
        try {
            const respuesta = await fetch("js/recursos/lavuelta.json");
            if (!respuesta.ok) throw new Error("No se ha podido leer el fichero lavuelta.json");
            const datos = await respuesta.json();
            const informacionEquipo = datos.equipos.find(e => e.codigo_uci === this.codigoUCI);
            this.alinearCiclistas(informacionEquipo);
        } catch (error) {
            console.error("Error al obtener el equipo: " + error.message);
        }
    }

    alinearCiclistas(informacionEquipo) {
        informacionEquipo.corredores.forEach(corredor => {
            const ciclista = new Ciclista(
                corredor.dorsal,
                corredor.nombre,
                corredor.apellidos,
                corredor.fecha_nacimiento,
                corredor.nacionalidad,
                corredor.nacionalidad_codigo
            );
            this.alineacion.push(ciclista);
        });
    }

    mostrarAlineacion() {
        const seccion = document.querySelector("main > section:last-of-type");
        const alineacionOrdenada = [...this.alineacion].sort((a, b) => a.getDorsal() - b.getDorsal());

        alineacionOrdenada.forEach(ciclista => {
            const articulo = document.createElement("article");

            const nombre = document.createElement("h4");
            nombre.textContent = ciclista.getNombreCompleto();
            articulo.appendChild(nombre);

            const icono = document.createElement("img");
            icono.src = "multimedia/icono.png";
            icono.alt = "Icono de un ciclista genérico";
            icono.width = 128;
            icono.height = 128;
            articulo.appendChild(icono);

            const dorsal = document.createElement("p");
            dorsal.textContent = "Dorsal: " + ciclista.getDorsal();
            articulo.appendChild(dorsal);

            const informacionAdicional = document.createElement("p");
            informacionAdicional.textContent = ciclista.getInformacionAdicional();
            articulo.appendChild(informacionAdicional);

            seccion.appendChild(articulo);
        });
    }
}

const equipo = new Equipo("NSN Cycling Team", "NSN", "Suiza");
equipo.rellenarAtributos();

const seccion = document.createElement("section");
const encabezado = document.createElement("h3");
encabezado.textContent = equipo.datosBasicos() + " - " + equipo.getPais();
seccion.appendChild(encabezado);
seccion.insertAdjacentHTML("beforeend", equipo.getInformacionSecundaria());

document.querySelector("main h2").insertAdjacentElement("afterend", seccion);

equipo.getPaginaWeb();

equipo.leerEquipo().then(() => equipo.mostrarAlineacion());
