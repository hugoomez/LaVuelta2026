# xml2altimetria.py
# -*- coding: utf-8 -*-
""""
Crea el archivo altimetria.svg con el perfil altimétrico de la etapa
a partir del archivo etapaEsquema.xml usando expresiones XPath

@version 1.0 30/Septiembre/2026
@author: UO306270. Universidad de Oviedo
"""

import sys
import math
import xml.etree.ElementTree as ET

class Svg(object):
    """
    Genera archivo SVG con polilíneas, polígonos, líneas, textos y círculos
    @version 1.0 30/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    def __init__(self,ancho,alto):
        """
        Crea el elemento raíz SVG con dimensiones y espacio de nombres
        """
        self.raiz = ET.Element('svg', xmlns="http://www.w3.org/2000/svg")
        self.raiz.set('width', str(ancho))
        self.raiz.set('height', str(alto))
        self.raiz.set('viewBox', '0 0 {} {}'.format(ancho, alto))

    def addRectangulo(self,x,y,ancho,alto,relleno):
        """
        Añade un elemento <rect>
        """
        rect = ET.SubElement(self.raiz, 'rect')
        rect.set('x', str(round(x,2))); rect.set('y', str(round(y,2)))
        rect.set('width', str(round(ancho,2))); rect.set('height', str(round(alto,2)))
        rect.set('fill', relleno)

    def addPoligono(self,puntos,relleno,colorBorde='none',grosorBorde='0'):
        """
        Añade un elemento <polygon> con polígono relleno
        """
        pg = ET.SubElement(self.raiz, 'polygon')
        pg.set('points', puntos)
        pg.set('fill', relleno); pg.set('stroke', colorBorde)
        pg.set('stroke-width', str(grosorBorde))

    def addPolilinea(self,puntos,color,grosor,relleno='none'):
        """
        Añade un elemento <polyline>
        """
        pl = ET.SubElement(self.raiz, 'polyline')
        pl.set('points', puntos); pl.set('fill', relleno)
        pl.set('stroke', color); pl.set('stroke-width', str(grosor))
        pl.set('stroke-linejoin', 'round')

    def addLinea(self,x1,y1,x2,y2,color,grosor,dasharray=''):
        """
        Añade un elemento <line>
        """
        ln = ET.SubElement(self.raiz, 'line')
        ln.set('x1', str(round(x1,2))); ln.set('y1', str(round(y1,2)))
        ln.set('x2', str(round(x2,2))); ln.set('y2', str(round(y2,2)))
        ln.set('stroke', color); ln.set('stroke-width', str(grosor))
        if dasharray:
            ln.set('stroke-dasharray', dasharray)

    def addTexto(self,x,y,texto,ancla,tamano,peso,color,rotacion=0):
        """
        Añade un elemento <text> con rotación opcional
        """
        t = ET.SubElement(self.raiz, 'text')
        t.set('x', str(round(x,2))); t.set('y', str(round(y,2)))
        t.set('text-anchor', ancla); t.set('font-size', str(tamano))
        t.set('font-weight', peso); t.set('fill', color)
        t.set('font-family', 'Arial, sans-serif')
        if rotacion != 0:
            t.set('transform',
                  'rotate({},{},{})'.format(rotacion, round(x,2), round(y,2)))
        t.text = texto

    def addCirculo(self,cx,cy,radio,relleno,borde='none',grosorBorde='0'):
        """
        Añade un elemento <circle>
        """
        c = ET.SubElement(self.raiz, 'circle')
        c.set('cx', str(round(cx,2))); c.set('cy', str(round(cy,2)))
        c.set('r', str(radio)); c.set('fill', relleno)
        c.set('stroke', borde); c.set('stroke-width', str(grosorBorde))

    def addEscudo(self,cx,cy,ancho,alto,colorFondo,texto,colorTexto):
        """
        Añade un escudo rectangular con texto centrado
        (simula los iconos de categoría de La Vuelta)
        """
        rx = cx - ancho / 2
        ry = cy - alto / 2
        rect = ET.SubElement(self.raiz, 'rect')
        rect.set('x', str(round(rx,2))); rect.set('y', str(round(ry,2)))
        rect.set('width', str(ancho)); rect.set('height', str(alto))
        rect.set('fill', colorFondo); rect.set('rx', '3')
        t = ET.SubElement(self.raiz, 'text')
        t.set('x', str(round(cx,2))); t.set('y', str(round(cy + 5,2)))
        t.set('text-anchor', 'middle'); t.set('font-size', '13')
        t.set('font-weight', 'bold'); t.set('fill', colorTexto)
        t.set('font-family', 'Arial, sans-serif')
        t.text = texto

    def escribir(self,nombreArchivoSVG):
        """
        Escribe el archivo SVG con declaración XML y codificación UTF-8
        """
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)
        arbol.write(nombreArchivoSVG, encoding='utf-8', xml_declaration=True)

    def ver(self):
        """
        Muestra el contenido SVG por consola. Se utiliza para depurar
        """
        ET.dump(self.raiz)

class Etapa(object):
    """
    Lee el archivo etapaEsquema.xml y obtiene sus datos con expresiones XPath
    @version 1.0 30/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    NS = {'u': 'http://www.uniovi.es'}

    def __init__(self,nombreArchivoXML):
        """
        Lee el archivo XML y construye el árbol DOM en memoria
        """
        self.raiz = ET.parse(nombreArchivoXML).getroot()

    def getTexto(self,nodo,expresion):
        """
        Devuelve el contenido del elemento obtenido con la expresión XPath
        """
        return nodo.find(expresion, self.NS).text.strip()

    def getNombre(self):
        """
        Devuelve el nombre de la etapa
        """
        return self.getTexto(self.raiz, 'u:nombre') # Expresión XPath

    def getNumero(self):
        """
        Devuelve el número de la etapa
        """
        return self.getTexto(self.raiz, 'u:numero') # Expresión XPath

    def getLongitudEtapa(self):
        """
        Devuelve la longitud total de la etapa en km
        """
        return float(self.getTexto(self.raiz, 'u:longitud')) # Expresión XPath

    def getDesnivel(self):
        """
        Devuelve el desnivel acumulado de la etapa
        """
        return self.getTexto(self.raiz, 'u:desnivel') # Expresión XPath

    def getLugarSalida(self):
        """
        Devuelve el nombre del lugar de salida
        """
        return self.getTexto(self.raiz, 'u:lugarSalida') # Expresión XPath

    def getLugarLlegada(self):
        """
        Devuelve el nombre del lugar de llegada
        """
        return self.getTexto(self.raiz, 'u:lugarLlegada') # Expresión XPath

    def getAltitudSalida(self):
        """
        Devuelve la altitud del punto de salida
        """
        nodo = self.raiz.find('u:coordenadasSalida', self.NS) # Expresión XPath
        return int(self.getTexto(nodo, 'u:altitud'))           # Expresión XPath

    def getAltitudLlegada(self):
        """
        Devuelve la altitud del punto de llegada
        """
        nodo = self.raiz.find('u:coordenadasLlegada', self.NS) # Expresión XPath
        return int(self.getTexto(nodo, 'u:altitud'))            # Expresión XPath

    def getHitos(self,tipo):
        """
        Devuelve la lista de hitos de un tipo (puertoMontana, sprintIntermedio...)
        """
        return self.raiz.findall('u:hitos/u:' + tipo, self.NS) # Expresión XPath

    def getDistancia(self,hito):
        """
        Devuelve la distancia del hito a la salida en km
        """
        return float(self.getTexto(hito, 'u:distancia')) # Expresión XPath

    def getAltitud(self,hito):
        """
        Devuelve la altitud del hito en metros
        """
        return int(self.getTexto(hito, 'u:altitud')) # Expresión XPath

class Xml2Altimetria(object):
    """
    Convierte la etapa del archivo XML en un archivo SVG con el perfil altimétrico
    estilo libro de ruta de La Vuelta
    @version 1.0 30/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    # Dimensiones del SVG
    ANCHO = 1200
    ALTO  = 600
    MARGEN_IZQ = 85       # espacio para nombre salida vertical
    MARGEN_DER = 85       # espacio para nombre llegada vertical
    MARGEN_SUP = 60       # espacio para etiquetas arriba del perfil
    MARGEN_INF = 170      # espacio para nombres verticales debajo del eje X

    # Colores estilo La Vuelta
    COLOR_PERFIL     = '#CC2222'    # rojo La Vuelta para el relleno
    COLOR_BORDE      = '#991111'    # rojo oscuro para la línea del perfil
    COLOR_SALIDA     = '#0099DD'    # azul para icono de salida
    COLOR_META       = '#BB0000'    # rojo para icono de meta
    COLOR_PUERTO     = '#CC2222'    # rojo para puertos
    COLOR_SPRINT     = '#66AA22'    # verde para sprint
    COLOR_BONIFICADO = '#9933CC'    # morado para bonificación

    # Tipos de hito con su color y texto del escudo
    HITOS = {'puertoMontana'   : (COLOR_PUERTO,     'cat'),
             'sprintIntermedio': (COLOR_SPRINT,      'SP'),
             'sprintBonificado': (COLOR_BONIFICADO, 'B'),
             'puntoAnonimo'    : ('#999999',         '')}

    def __init__(self,nombreArchivoXML,nombreArchivoSVG):
        """
        Guarda los nombres de los archivos y calcula el área de dibujo
        """
        self.nombreArchivoXML = nombreArchivoXML
        self.nombreArchivoSVG = nombreArchivoSVG
        self.anchoPlot = self.ANCHO - self.MARGEN_IZQ - self.MARGEN_DER
        self.altoPlot  = self.ALTO  - self.MARGEN_SUP - self.MARGEN_INF

    def getOrdenPunto(self,punto):
        """
        Clave para ordenar los puntos por distancia
        """
        return punto[0]

    def transformarX(self,distancia,maxDistancia):
        """
        Transforma la distancia (km) a coordenada X del SVG
        """
        return self.MARGEN_IZQ + (distancia / maxDistancia) * self.anchoPlot

    def transformarY(self,altitud,minAlt,maxAlt):
        """
        Transforma la altitud (m) a coordenada Y del SVG (eje invertido)
        """
        yBase = self.MARGEN_SUP + self.altoPlot
        return yBase - ((altitud - minAlt) / (maxAlt - minAlt)) * self.altoPlot

    def dibujarEscalaAltitud(self,svg,minAlt,maxAlt):
        """
        Dibuja la escala vertical de altitud a la izquierda con líneas horizontales
        """
        yBase = self.MARGEN_SUP + self.altoPlot
        xIzq  = self.MARGEN_IZQ

        """Líneas horizontales de referencia cada 200 m"""
        paso = 200
        alt = int(math.ceil(minAlt / paso)) * paso
        while alt <= maxAlt:
            y = self.transformarY(alt, minAlt, maxAlt)
            """Línea horizontal de referencia punteada"""
            svg.addLinea(xIzq, y, xIzq + self.anchoPlot, y, '#CCCCCC', 0.5, '3,3')
            """Etiqueta de altitud"""
            svg.addTexto(xIzq - 5, y + 4, str(int(alt)), 'end', '9', 'normal', '#555')
            alt += paso

    def dibujarEjeX(self,svg,maxDist):
        """
        Dibuja el eje X horizontal (línea base del perfil)
        """
        yBase = self.MARGEN_SUP + self.altoPlot
        svg.addLinea(self.MARGEN_IZQ, yBase,
                     self.MARGEN_IZQ + self.anchoPlot, yBase, 'black', 1.5)

    def dibujarPerfil(self,svg,puntos,maxDist,minAlt,maxAlt):
        """
        Dibuja el polígono relleno rojo del perfil altimétrico y la línea de contorno
        """
        yBase = self.MARGEN_SUP + self.altoPlot

        """Construir cadena de puntos del polígono (empieza y acaba en la base)"""
        puntosPoligono = '{},{}'.format(
            round(self.transformarX(puntos[0][0], maxDist), 2), round(yBase, 2))
        puntosLinea = ''

        for dist, alt, tipo, hito in puntos:
            x = round(self.transformarX(dist, maxDist), 2)
            y = round(self.transformarY(alt, minAlt, maxAlt), 2)
            coord = '{},{}'.format(x, y)
            puntosPoligono += ' ' + coord
            puntosLinea += (' ' + coord) if puntosLinea else coord

        """Cerrar polígono por la base"""
        xFinal = round(self.transformarX(puntos[-1][0], maxDist), 2)
        puntosPoligono += ' {},{}'.format(xFinal, round(yBase, 2))

        """Relleno rojo del perfil"""
        svg.addPoligono(puntosPoligono, self.COLOR_PERFIL, self.COLOR_BORDE, '1')

        """Línea de contorno superior"""
        svg.addPolilinea(puntosLinea, self.COLOR_BORDE, 2)

    def dibujarPuntoEtiquetado(self,svg,x,yPerfil,yBase,nombre,altitud,
                                distancia,tipo,hito):
        """
        Dibuja la línea vertical, el texto vertical debajo, el km,
        y la etiqueta de altitud encima del perfil para un punto etiquetado.
        Estilo libro de ruta La Vuelta.
        """
        """Línea vertical desde el perfil hasta debajo del eje X"""
        svg.addLinea(x, yPerfil, x, yBase + 5, '#555555', 0.8)

        """Distancia en km debajo del eje"""
        svg.addTexto(x, yBase + 18, str(distancia), 'middle', '9', 'normal', '#333')

        """Nombre del punto en vertical debajo de la distancia"""
        svg.addTexto(x - 2, yBase + 28, nombre, 'end', '9', 'normal', '#333', -90)

        """Etiqueta con altitud encima del perfil"""
        textoAlt = '/ ' + str(altitud) + ' m'
        svg.addTexto(x + 3, yPerfil - 25, textoAlt, 'start', '8',
                     'normal', '#333', -90)

        """Escudo o icono según el tipo de punto"""
        if tipo == 'salida':
            svg.addEscudo(x, yPerfil - 15, 22, 22, self.COLOR_SALIDA, 'S', 'white')
        elif tipo == 'llegada':
            svg.addEscudo(x, yPerfil - 15, 22, 22, self.COLOR_META, 'M', 'white')
        elif tipo == 'puertoMontana':
            cat = hito.get('categoria')
            svg.addEscudo(x, yPerfil - 15, 22, 22, self.COLOR_PUERTO, cat, 'white')
        elif tipo == 'sprintIntermedio':
            svg.addEscudo(x, yPerfil - 15, 22, 22, self.COLOR_SPRINT, 'SP', 'white')
        elif tipo == 'sprintBonificado':
            svg.addEscudo(x, yPerfil - 15, 22, 22, self.COLOR_BONIFICADO, 'B', 'white')

    def getNombrePunto(self,tipo,hito,etapa):
        """
        Devuelve el nombre legible del punto para la etiqueta vertical
        """
        if tipo == 'salida':
            return etapa.getLugarSalida()  # Expresión XPath
        elif tipo == 'llegada':
            return etapa.getLugarLlegada() # Expresión XPath
        elif tipo == 'puertoMontana':
            nombre = hito.get('nombre')    # atributo opcional
            if nombre is not None:
                return nombre
            cat = hito.get('categoria')
            return 'Puerto (' + cat + 'ª cat.)'
        elif tipo == 'sprintIntermedio':
            nombre = hito.get('nombre')
            return nombre if nombre else 'Sprint intermedio'
        elif tipo == 'sprintBonificado':
            nombre = hito.get('nombre')
            return nombre if nombre else 'Sprint bonificado'
        elif tipo == 'puntoAnonimo':
            nombre = hito.get('nombre')
            return nombre if nombre else ''
        return ''

    def convertir(self):
        """
        Lee el archivo XML y escribe el archivo SVG con el perfil altimétrico
        """
        etapa = Etapa(self.nombreArchivoXML)

        """Recopilar todos los puntos: (distancia, altitud, tipo, hito/None)"""
        puntos = []

        """Punto de salida"""
        puntos.append((0.0, etapa.getAltitudSalida(), 'salida', None))

        """Hitos de todos los tipos"""
        for tipo in self.HITOS:
            for hito in etapa.getHitos(tipo):
                dist = etapa.getDistancia(hito) # Expresión XPath
                alt  = etapa.getAltitud(hito)   # Expresión XPath
                puntos.append((dist, alt, tipo, hito))

        """Punto de llegada"""
        puntos.append((etapa.getLongitudEtapa(), etapa.getAltitudLlegada(),
                       'llegada', None))

        """Ordenar por distancia"""
        puntos.sort(key=self.getOrdenPunto)

        """Calcular rangos de los ejes"""
        maxDist = max(p[0] for p in puntos)
        altitudes = [p[1] for p in puntos]
        minAlt = 0
        maxAlt = int(math.ceil(max(altitudes) / 200.0)) * 200
        if maxAlt <= max(altitudes):
            maxAlt += 200

        yBase = self.MARGEN_SUP + self.altoPlot

        """Crear el archivo SVG"""
        nuevoSVG = Svg(self.ANCHO, self.ALTO)

        """Fondo blanco"""
        nuevoSVG.addRectangulo(0, 0, self.ANCHO, self.ALTO, 'white')

        """Escala de altitud (líneas horizontales y etiquetas)"""
        self.dibujarEscalaAltitud(nuevoSVG, minAlt, maxAlt)

        """Eje X"""
        self.dibujarEjeX(nuevoSVG, maxDist)

        """Perfil relleno en rojo"""
        self.dibujarPerfil(nuevoSVG, puntos, maxDist, minAlt, maxAlt)

        """Etiquetas de los puntos importantes con líneas verticales y nombres"""
        for dist, alt, tipo, hito in puntos:
            """Solo etiquetar puntos importantes (no puntos anónimos sin nombre)"""
            nombre = self.getNombrePunto(tipo, hito, etapa)
            if nombre == '':
                continue

            x = self.transformarX(dist, maxDist)
            y = self.transformarY(alt, minAlt, maxAlt)

            self.dibujarPuntoEtiquetado(nuevoSVG, x, y, yBase, nombre, alt,
                                         dist, tipo, hito)

        """Nombre grande de salida a la izquierda (vertical)"""
        xSalida = self.transformarX(0, maxDist)
        ySalida = self.transformarY(etapa.getAltitudSalida(), minAlt, maxAlt)
        nuevoSVG.addTexto(12, yBase, etapa.getLugarSalida().upper(),
                          'end', '13', 'bold', '#333', -90)
        nuevoSVG.addTexto(26, yBase,
                          '/ ' + str(etapa.getAltitudSalida()) + ' m',
                          'end', '10', 'normal', '#555', -90)

        """Nombre grande de llegada a la derecha (vertical)"""
        xLlegada = self.transformarX(maxDist, maxDist)
        nuevoSVG.addTexto(self.ANCHO - 30, yBase,
                          etapa.getLugarLlegada().upper(),
                          'end', '13', 'bold', '#333', -90)
        nuevoSVG.addTexto(self.ANCHO - 16, yBase,
                          '/ ' + str(etapa.getAltitudLlegada()) + ' m',
                          'end', '10', 'normal', '#555', -90)

        """Etiqueta de desnivel positivo centrada abajo"""
        nuevoSVG.addTexto(self.ANCHO / 2, self.ALTO - 10,
                          'Desnivel positivo: ' + etapa.getDesnivel() + ' m',
                          'middle', '13', 'bold', '#333')

        """Etiqueta km al final del eje"""
        nuevoSVG.addTexto(self.MARGEN_IZQ + self.anchoPlot + 5, yBase + 18,
                          str(maxDist) + ' km', 'start', '9', 'normal', '#333')

        """Escritura del archivo SVG"""
        nuevoSVG.escribir(self.nombreArchivoSVG)
        print("Creado el archivo: ", self.nombreArchivoSVG)

    @staticmethod
    def main():
        """
        Programa principal
        """
        print(Xml2Altimetria.__doc__)

        nombreXML = "etapaEsquema.xml"
        nombreSVG = "altimetria.svg"

        """Los nombres de los archivos se pueden pasar como argumentos"""
        if len(sys.argv) > 1:
            nombreXML = sys.argv[1]
        if len(sys.argv) > 2:
            nombreSVG = sys.argv[2]

        try:
            Xml2Altimetria(nombreXML, nombreSVG).convertir()
        except IOError:
            print('No se encuentra el archivo ', nombreXML)
        except ET.ParseError:
            print("Error procesando el archivo XML = ", nombreXML)
        except AttributeError:
            print("Faltan elementos en el archivo XML = ", nombreXML)

if __name__ == "__main__":
    Xml2Altimetria.main()
