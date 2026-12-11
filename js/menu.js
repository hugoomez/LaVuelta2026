"use strict";

class Menu {
    constructor() {
        this.boton = document.querySelector("header > button");
        this.menu = document.querySelector("header > nav");
        this.boton.addEventListener("click", () => this.desplegar());
    }

    desplegar() {
        const nav = document.querySelector("nav");
        const abierto = nav.classList.toggle("abierto");
        this.boton.textContent = abierto ? "x" : "☰";
        this.boton.setAttribute("aria-expanded", String(abierto));
    }
}

const menu = new Menu();
