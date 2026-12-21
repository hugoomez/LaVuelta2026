class Buscador {
    constructor() {
        this.lupa = document.querySelector("search > label > img");
        this.entrada = document.querySelector("search > input");

        this.lupa.addEventListener("click", this.buscar.bind(this));
        this.entrada.addEventListener("keypress", (event) => {
            if (event.key === "Enter") {
                this.buscar();
            }
        });
    }

    buscar() {
        this.limpiar_busqueda();

        const resultados = [];
        const texto_buscar = this.entrada.value.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

        if (texto_buscar !== "") {
            const expresion = new RegExp(texto_buscar, "gi");
            const recorrido = document.createTreeWalker(document.querySelector("body"), NodeFilter.SHOW_TEXT);

            let nodo = recorrido.nextNode();
            while (nodo !== null) {
                // con el flag g, test() guarda la posición; se reinicia para cada nodo
                expresion.lastIndex = 0;
                const padre = nodo.parentNode.nodeName;
                if (padre !== "SCRIPT" && padre !== "STYLE" && expresion.test(nodo.textContent)) {
                    resultados.push(nodo);
                }
                nodo = recorrido.nextNode();
            }

            resultados.forEach(node => {
                const partes = node.textContent.split(new RegExp(`(${texto_buscar})`, "gi"));
                node.replaceWith(...partes.map((parte, indice) => {
                    if (indice % 2 === 0) return document.createTextNode(parte);
                    const marca = document.createElement("mark");
                    marca.textContent = parte;
                    return marca;
                }));
            });
        }
    }

    limpiar_busqueda() {
        document.querySelectorAll("mark").forEach(marca => {
            marca.replaceWith(document.createTextNode(marca.textContent));
        });
        document.body.normalize();
    }
}

const buscador = new Buscador();
