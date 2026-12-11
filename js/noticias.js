"use strict";

class Noticias {
    constructor(busqueda) {
        this.busqueda = busqueda;
        this.url = "https://api.thenewsapi.com/v1/news/all";
        this.noticias = [];
    }

    buscar() {
        const apikey = "rp7wTuZqP6BO6buNfmgRabOj83q7fExRP3EUZIgN";
        const parametros = new URLSearchParams({
            api_token: apikey,
            search: this.busqueda,
            language: "es,en",
            sort: "published_at"
        });

        return fetch(this.url + "?" + parametros.toString())
            .then(respuesta => {
                if (!respuesta.ok) throw new Error("No se han podido obtener las noticias (" + respuesta.status + ")");
                return respuesta.json();
            });
    }

    procesarInformacion(json) {
        json.data.forEach(noticia => {
            this.noticias.push({
                titular: noticia.title,
                entradilla: noticia.description !== "" ? noticia.description : noticia.snippet,
                enlace: noticia.url,
                fuente: noticia.source
            });
        });
    }

    mostrarNoticias() {
        const seccion = $("<section></section>");
        seccion.append($("<h3></h3>").text("Noticias"));

        this.noticias.forEach(noticia => {
            const articulo = $("<article></article>");
            const enlace = $("<a></a>")
                .attr("href", noticia.enlace)
                .text("Leer la noticia en " + noticia.fuente);

            articulo.append($("<h4></h4>").text(noticia.titular))
                .append($("<p></p>").text(noticia.entradilla))
                .append($("<p></p>").append(enlace));
            seccion.append(articulo);
        });

        $("main").append(seccion);
    }
}

const noticias = new Noticias("\"Vuelta a España\" | \"NSN Cycling\"");
noticias.buscar()
    .then(json => {
        noticias.procesarInformacion(json);
        noticias.mostrarNoticias();
    })
    .catch(error => console.error("Error al obtener las noticias: " + error.message));
