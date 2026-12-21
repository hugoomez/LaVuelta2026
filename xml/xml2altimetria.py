# xml2altimetria.py
# -*- coding: utf-8 -*-
"""
Crea el archivo altimetria.svg con el perfil altimétrico de la etapa
a partir del archivo etapaEsquema.xml usando expresiones XPath

@version 1.0 30/Septiembre/2026
@author: UO306270. Universidad de Oviedo
"""

import sys
import xml.etree.ElementTree as ET

class Svg(object):
    """
    Genera archivo SVG con rectángulos, polilíneas, líneas y textos
    @version 1.0 30/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    def __init__(self,ancho,alto):
        """
        Crea el elemento raíz svg
        """
        self.raiz = ET.Element('svg', xmlns="http://www.w3.org/2000/svg")
        self.raiz.set('width', '640')
        self.raiz.set('height', '384')
        self.raiz.set('viewBox', '0 0 {} {}'.format(ancho, alto))

    def addRect(self,x,y,ancho,alto,relleno):
        """
        Añade un elemento <rect>
        """
        rect = ET.SubElement(self.raiz, 'rect')
        rect.set('x', str(x))
        rect.set('y', str(y))
        rect.set('width', str(ancho))
        rect.set('height', str(alto))
        rect.set('fill', relleno)

    def addPolyline(self,puntos,relleno,color):
        """
        Añade un elemento <polyline>
        """
        polilinea = ET.SubElement(self.raiz, 'polyline')
        polilinea.set('points', puntos)
        polilinea.set('fill', relleno)
        polilinea.set('stroke', color)
        polilinea.set('stroke-width', '2')

    def addLine(self,x1,y1,x2,y2,color):
        """
        Añade un elemento <line>
        """
        linea = ET.SubElement(self.raiz, 'line')
        linea.set('x1', str(x1))
        linea.set('y1', str(y1))
        linea.set('x2', str(x2))
        linea.set('y2', str(y2))
        linea.set('stroke', color)
        linea.set('stroke-width', '1')

    def addText(self,x,y,texto,tamano,rotacion=0):
        """
        Añade un elemento <text>, horizontal o girado
        """
        t = ET.SubElement(self.raiz, 'text')
        t.set('x', str(x))
        t.set('y', str(y))
        t.set('font-size', str(tamano))
        t.set('font-family', 'Verdana, sans-serif')
        if rotacion != 0:
            t.set('transform', 'rotate({})'.format(rotacion))
        t.text = texto

    def escribir(self,nombreArchivoSVG):
        """
        Escribe el archivo SVG con declaración y codificación
        """
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)
        arbol.write(nombreArchivoSVG, encoding='utf-8', xml_declaration=True)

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

    def getTexto(self,expresion):
        """
        Devuelve el contenido del elemento obtenido con la expresión XPath
        """
        return self.raiz.find(expresion, self.NS).text.strip()

    def getPuntos(self):
        """
        Devuelve una lista con (distancia, altitud, etiqueta) de la salida,
        los hitos y la llegada, ordenada por la distancia
        """
        puntos = []

        # Salida
        altitud = int(self.getTexto('u:coordenadasSalida/u:altitud'))   # Expresión XPath
        puntos.append((0.0, altitud, self.getTexto('u:lugarSalida')))   # Expresión XPath

        # Puertos de montaña
        for hito in self.raiz.findall('u:hitos/u:puertoMontana', self.NS):   # Expresión XPath
            distancia = float(hito.find('u:distancia', self.NS).text)       # Expresión XPath
            altitud = int(hito.find('u:altitud', self.NS).text)             # Expresión XPath
            puntos.append((distancia, altitud, 'Puerto ' + hito.get('categoria') + 'ª cat.'))

        # Sprints intermedios
        for hito in self.raiz.findall('u:hitos/u:sprintIntermedio', self.NS):  # Expresión XPath
            distancia = float(hito.find('u:distancia', self.NS).text)         # Expresión XPath
            altitud = int(hito.find('u:altitud', self.NS).text)               # Expresión XPath
            puntos.append((distancia, altitud, 'Sprint intermedio'))

        # Resto de hitos (sin etiqueta)
        for tipo in ['sprintBonificado', 'puntoAnonimo']:
            for hito in self.raiz.findall('u:hitos/u:' + tipo, self.NS):    # Expresión XPath
                distancia = float(hito.find('u:distancia', self.NS).text)   # Expresión XPath
                altitud = int(hito.find('u:altitud', self.NS).text)         # Expresión XPath
                puntos.append((distancia, altitud, ''))

        # Llegada
        distancia = float(self.getTexto('u:longitud'))                  # Expresión XPath
        altitud = int(self.getTexto('u:coordenadasLlegada/u:altitud'))  # Expresión XPath
        puntos.append((distancia, altitud, self.getTexto('u:lugarLlegada')))  # Expresión XPath

        puntos.sort()
        return puntos

class Altimetria(object):
    """
    Genera el archivo SVG con el perfil altimétrico de la etapa
    @version 1.0 30/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    def __init__(self,etapa):
        """
        Guarda los puntos de la etapa y la distancia total
        """
        self.puntos = etapa.getPuntos()
        self.distanciaTotal = self.puntos[-1][0]

    def generar(self,nombreArchivoSVG):
        """
        Dibuja el perfil, la escala de altitudes y las etiquetas de los puntos
        """
        svg = Svg(1200, 720)
        svg.addRect(0, 0, 1200, 720, 'white')

        # Escala de altitudes cada 500 m
        for altitud in range(0, 2001, 500):
            y = round(340 - altitud * 260 / 2000, 1)
            svg.addLine(80, y, 1120, y, '#CCCCCC')
            svg.addText(10, y + 4, str(altitud) + ' m', 12)

        # Perfil: polilínea cerrada por la base y rellena
        vertices = '80,340'
        for distancia, altitud, etiqueta in self.puntos:
            x = round(80 + distancia * 1040 / self.distanciaTotal, 1)
            y = round(340 - altitud * 260 / 2000, 1)
            vertices += ' ' + str(x) + ',' + str(y)
        vertices += ' 1120,340 80,340'
        svg.addPolyline(vertices, '#E8A33D', '#13315C')

        # Etiquetas de la salida, los hitos con nombre y la llegada
        # (si dos puntos están en el mismo km se juntan en una sola etiqueta)
        etiquetas = []
        for distancia, altitud, etiqueta in self.puntos:
            if etiqueta == '':
                continue
            if len(etiquetas) > 0 and etiquetas[-1][0] == distancia:
                etiquetas[-1][2] = etiquetas[-1][2] + ' / ' + etiqueta
            else:
                etiquetas.append([distancia, altitud, etiqueta])

        for distancia, altitud, etiqueta in etiquetas:
            x = round(80 + distancia * 1040 / self.distanciaTotal, 1)
            y = round(340 - altitud * 260 / 2000, 1)
            svg.addLine(x, y, x, 350, '#555555')
            # al girar el texto se intercambian x e y
            svg.addText(round(-(y - 8), 1), round(x - 4, 1), str(altitud) + ' m', 12, -90)
            svg.addText(355, round(-(x + 4), 1), etiqueta + ' - km ' + str(distancia), 12, 90)

        svg.escribir(nombreArchivoSVG)
        print('Creado el archivo:', nombreArchivoSVG)

class Main(object):
    """
    Programa principal
    """
    def ejecutar(self):
        """
        Lee los nombres de los archivos y genera la altimetría
        """
        nombreXML = 'etapaEsquema.xml'
        nombreSVG = 'altimetria.svg'
        if len(sys.argv) > 2:
            nombreXML = sys.argv[1]
            nombreSVG = sys.argv[2]

        try:
            etapa = Etapa(nombreXML)
            Altimetria(etapa).generar(nombreSVG)
        except IOError:
            print('No se encuentra el archivo', nombreXML)
        except ET.ParseError:
            print('Error procesando el archivo XML', nombreXML)

if __name__ == '__main__':
    Main().ejecutar()
