/* El BOE en llano — «En un vistazo» se retiró el 08/12/2026: vistazo.html lleva cada ancla antigua al sitio donde
   está ahora su tema. #v-quien y #v-orden los crea funciona.js en guia.html. Con replace, «atrás» no vuelve aquí. */

"use strict";

const DESTINOS_VISTAZO = {
  "#v-elige": "guia.html#v-quien",
  "#v-ley": "guia.html#v-orden",
  "#v-decide": "guia.html#g-decide",
  "#v-dinero": "dinero.html",
  "#v-tribunales": "tribunales.html",
  "#v-umbral": "umbrales.html",
};

location.replace(DESTINOS_VISTAZO[location.hash] || "legislatura.html");
