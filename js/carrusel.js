"use strict";

class Carrusel {
    constructor(busqueda) {
        this.busqueda = busqueda;
        this.actual = 0;
        this.maximo = 4;
        this.fotografias = [];
    }

    getFotografias() {
        const flickrAPI = "https://api.flickr.com/services/feeds/photos_public.gne?jsoncallback=?";

        return $.getJSON(flickrAPI, {
            tags: this.busqueda,
            tagmode: "all",
            format: "json"
        });
    }

    procesarJSONFotografias(json) {
        $.each(json.items, (indice, foto) => {
            if (indice > this.maximo) return false;
            this.fotografias.push({
                url: foto.media.m.replace("_m.", "_z."), // tamaño z: 640 px en el lado mayor
                titulo: foto.title !== "" ? foto.title : "Fotografía de " + this.busqueda
            });
        });
        this.maximo = this.fotografias.length - 1;
    }

    mostrarFotografias() {
        const articulo = $("<article></article>");
        const encabezado = $("<h2></h2>").text("Instantáneas de LaVuelta");
        const imagen = $("<img />")
            .attr("src", this.fotografias[this.actual].url)
            .attr("alt", this.fotografias[this.actual].titulo);

        articulo.append(encabezado).append(imagen);
        $("main > h2").after(articulo);

        setInterval(this.cambiarFotografia.bind(this), 3000);
    }

    cambiarFotografia() {
        this.actual = this.actual < this.maximo ? this.actual + 1 : 0;

        $("article h2 + img")
            .attr("src", this.fotografias[this.actual].url)
            .attr("alt", this.fotografias[this.actual].titulo);
    }
}

const carrusel = new Carrusel("lavuelta2026");
carrusel.getFotografias()
    .done((json) => {
        carrusel.procesarJSONFotografias(json);
        if (carrusel.fotografias.length > 0) {
            carrusel.mostrarFotografias();
        } else {
            console.error("El servicio de Flickr no ha devuelto fotografías para " + carrusel.busqueda);
        }
    })
    .fail(() => console.error("No se han podido obtener las fotografías de Flickr"));
