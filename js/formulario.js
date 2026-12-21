class Formulario {
    constructor() {
        this.puntuacion = 0;
        this.dureza = "";
        this.descripcion = "";
        this.usuario = "";

        const boton = document.querySelector('button[type="submit"]');
        boton.addEventListener("click", (event) => this.analizar(event));
    }

    analizar(event) {
        event.preventDefault();
        this.puntuacion = 0;

        const form = event.target.closest("form");

        const numeroEtapa = form.querySelector('input[name="numero-etapa"]').value;
        const fecha = form.querySelector('input[name="fecha"]').value;
        const salida = form.querySelector('select[name="salida"]').value;
        const llegada = form.querySelector('select[name="llegada"]').value;
        const tipo = form.querySelector('input[name="tipo"]:checked');
        const hitos = form.querySelectorAll('input[name="hito"]:checked');
        const longitud = form.querySelector('input[name="longitud"]').value;
        const desnivel = form.querySelector('input[name="desnivel"]').value;

        this.dureza = form.querySelector('input[name="dureza"]').value;
        this.descripcion = form.querySelector('textarea[name="descripcion"]').value;
        this.usuario = form.querySelector('input[name="usuario"]').value;

        if (Number(numeroEtapa) === 7) {
            this.puntuacion++;
        }

        if (fecha === "2026-08-28") {
            this.puntuacion++;
        }

        if (salida === "Vall d'Alba") {
            this.puntuacion++;
        }

        if (llegada === "Aramón Valdelinares") {
            this.puntuacion++;
        }

        if (tipo && tipo.value === "montana") {
            this.puntuacion++;
        }

        // hitos
        if (hitos.length === 2 &&
            form.querySelector('input[name="hito"][value="Puerto de montaña"]').checked &&
            form.querySelector('input[name="hito"][value="Sprint intermedio"]').checked) {
            this.puntuacion++;
        }

        if (Number(longitud) === 149.8) {
            this.puntuacion++;
        }

        if (Number(desnivel) === 3685) {
            this.puntuacion++;
        }

        this.calificar();
    }

    calificar() {
        const anterior = document.querySelector("form + p");
        if (anterior != null) anterior.remove();
        const parrafo = document.createElement("p");
        parrafo.textContent = this.usuario + " has obtenido " + this.puntuacion +
            " puntos, la dureza que has asignado a la etapa es " + this.dureza +
            " y tu descripción " + this.descripcion;
        document.querySelector("form").insertAdjacentElement("afterend", parrafo);
    }
}

const formulario = new Formulario();
