# xml2kml.py
# # -*- coding: utf-8 -*-
""""
Crea el archivo etapa.kml con la planimetría de la etapa
a partir del archivo etapaEsquema.xml usando expresiones XPath

@version 1.0 25/Septiembre/2026
@author: UO306270. Universidad de Oviedo
"""

import sys
import xml.etree.ElementTree as ET

class Kml(object):
    """
    Genera archivo KML con puntos y líneas
    @version 1.1 19/Octumbre/2024
    @author: Juan Manuel Cueva Lovelle. Universidad de Oviedo
    """
    def __init__(self,nombre):
        """
        Crea el elemento raíz y el espacio de nombres
        """
        self.raiz = ET.Element('kml', xmlns="http://www.opengis.net/kml/2.2")
        self.doc = ET.SubElement(self.raiz,'Document')
        ET.SubElement(self.doc,'name').text = nombre

    def addPlacemark(self,nombre,descripcion,long,lat,alt, modoAltitud, color):
        """
        Añade un elemento <Placemark> con puntos <Point>
        """
        pm = ET.SubElement(self.doc,'Placemark')
        ET.SubElement(pm,'name').text = nombre
        ET.SubElement(pm,'description').text = descripcion
        punto = ET.SubElement(pm,'Point')
        ET.SubElement(punto,'coordinates').text = '{},{},{}'.format(long,lat,alt)
        ET.SubElement(punto,'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        icono = ET.SubElement(estilo, 'IconStyle')
        ET.SubElement (icono, 'color').text = color
        # Chincheta blanca: el color se multiplica por el del icono, y sobre la
        # amarilla por defecto el azul de los sprints se veía negro
        imagen = ET.SubElement(icono, 'Icon')
        ET.SubElement (imagen, 'href').text = 'http://maps.google.com/mapfiles/kml/pushpin/wht-pushpin.png'

    def addLineString(self,nombre,extrude,tesela, listaCoordenadas, modoAltitud, color, ancho):
        """
        Añade un elemento <Placemark> con líneas <LineString>
        """
        pm = ET.SubElement(self.doc,'Placemark')
        ET.SubElement(pm,'name').text = nombre
        ls = ET.SubElement(pm, 'LineString')
        ET.SubElement(ls,'extrude').text = extrude
        ET.SubElement(ls,'tessellate').text = tesela
        ET.SubElement(ls,'coordinates').text = listaCoordenadas
        ET.SubElement(ls,'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        linea = ET.SubElement(estilo, 'LineStyle')
        ET.SubElement (linea, 'color').text = color
        ET.SubElement (linea, 'width').text = ancho

    def escribir(self,nombreArchivoKML):
        """
        Escribe el archivo KML con declaración y codificación
        """
        arbol = ET.ElementTree(self.raiz)
        """
        Introduce indentacióon y saltos de línea
        para generar XML en modo texto
        """
        ET.indent(arbol)
        arbol.write(nombreArchivoKML, encoding='utf-8', xml_declaration=True)

    def ver(self):
        """
        Muestra el archivo KML. Se utiliza para depurar
        """
        print("\nElemento raiz = ", self.raiz.tag)

        if self.raiz.text != None:
            print("Contenido = "    , self.raiz.text.strip('\n')) #strip() elimina los '\n' del string
        else:
            print("Contenido = "    , self.raiz.text)

        print("Atributos = "    , self.raiz.attrib)

        # Recorrido de los elementos del árbol
        for hijo in self.raiz.findall('.//'): # Expresión XPath
            print("\nElemento = " , hijo.tag)
            if hijo.text != None:
                print("Contenido = ", hijo.text.strip('\n')) #strip() elimina los '\n' del string
            else:
                print("Contenido = ", hijo.text)
            print("Atributos = ", hijo.attrib)

class Etapa(object):
    """
    Lee el archivo etapaEsquema.xml y obtiene sus datos con expresiones XPath
    @version 1.0 25/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    # Espacio de nombres del archivo etapaEsquema.xml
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
        return nodo.find(expresion, self.NS).text.strip() #strip() elimina los espacios del string

    def getNombre(self):
        """
        Devuelve el nombre de la etapa
        """
        return self.getTexto(self.raiz, 'u:nombre') # Expresión XPath

    def getPunto(self,nodo):
        """
        Devuelve la longitud, latitud y altitud de un nodo
        """
        longitud = self.getTexto(nodo, 'u:longitudGeo') # Expresión XPath
        latitud = self.getTexto(nodo, 'u:latitudGeo')   # Expresión XPath
        altitud = self.getTexto(nodo, 'u:altitud')      # Expresión XPath
        return (longitud, latitud, altitud)

    def getSalida(self):
        """
        Devuelve las coordenadas de la salida
        """
        return self.getPunto(self.raiz.find('u:coordenadasSalida', self.NS)) # Expresión XPath

    def getLlegada(self):
        """
        Devuelve las coordenadas de la llegada
        """
        return self.getPunto(self.raiz.find('u:coordenadasLlegada', self.NS)) # Expresión XPath

    def getHitos(self,tipo):
        """
        Devuelve la lista de hitos de un tipo (puertoMontana, sprintIntermedio...)
        """
        return self.raiz.findall('u:hitos/u:' + tipo, self.NS) # Expresión XPath

    def getDistancia(self,hito):
        """
        Devuelve la distancia del hito a la salida
        """
        return float(self.getTexto(hito, 'u:distancia')) # Expresión XPath

class Xml2Kml(object):
    """
    Convierte la etapa del archivo XML en un archivo KML
    @version 1.0 25/Septiembre/2026
    @author: UO306270. Universidad de Oviedo
    """
    TIPOS = ['puertoMontana', 'sprintIntermedio', 'sprintBonificado', 'puntoAnonimo']

    def __init__(self,nombreArchivoXML,nombreArchivoKML):
        """
        Guarda los nombres de los archivos de entrada y salida
        """
        self.nombreArchivoXML = nombreArchivoXML
        self.nombreArchivoKML = nombreArchivoKML

    def getOrdenHito(self,hito):
        """
        Clave para ordenar los hitos por distancia
        """
        return hito[0]

    def getDescripcion(self,etapa,tipo,hito):
        """
        Devuelve la descripción del hito
        """
        descripcion = 'Km ' + etapa.getTexto(hito, 'u:distancia') # Expresión XPath
        if tipo == 'puertoMontana':
            descripcion = descripcion + ' - Categoría ' + hito.get('categoria')
        return descripcion

    def getNombreHito(self,tipo,hito,numero):
        """Devuelve el nombre del hito"""
        if tipo == 'puertoMontana':
            nombre = 'Puerto de montaña'
        elif tipo == 'sprintIntermedio':
            nombre = 'Sprint intermedio'
        elif tipo == 'sprintBonificado':
            nombre = 'Sprint bonificado'
        else:
            nombre = 'Punto'
        if tipo == 'puntoAnonimo':
            nombre = nombre + ' ' + str(numero)
        if hito.get('nombre') != None:
            nombre = hito.get('nombre')
        return nombre

    def convertir(self):
        """
        Lee el archivo XML y escribe el archivo KML
        """
        etapa = Etapa(self.nombreArchivoXML)

        nuevoKML = Kml(etapa.getNombre())

        """Hitos de todos los tipos ordenados por distancia a la salida"""
        hitos = []
        for tipo in self.TIPOS:
            for hito in etapa.getHitos(tipo):
                hitos.append((etapa.getDistancia(hito), tipo, hito))
        hitos.sort(key=self.getOrdenHito)

        """Punto de salida"""
        salida = etapa.getSalida()
        nuevoKML.addPlacemark('Salida', 'Km 0',
                              salida[0], salida[1], salida[2],
                              'clampToGround', 'ff0000ff')  # rojo
        coordenadasRuta = salida[0] + ',' + salida[1] + ',' + salida[2]

        """Puntos de los hitos"""
        numeroAnonimo = 0
        for distancia, tipo, hito in hitos:
            if tipo == 'puntoAnonimo':
                numeroAnonimo = numeroAnonimo + 1
            punto = etapa.getPunto(hito)
            if tipo == 'puertoMontana':
                color = 'ff00ff00'
            elif tipo == 'sprintIntermedio' or tipo == 'sprintBonificado':
                color = 'ffff0000'
            else:
                color = 'ff00ffff'
            nuevoKML.addPlacemark(self.getNombreHito(tipo, hito, numeroAnonimo),
                                  self.getDescripcion(etapa, tipo, hito),
                                  punto[0], punto[1], punto[2],
                                  'clampToGround', color)
            coordenadasRuta = coordenadasRuta + '\n' + punto[0] + ',' + punto[1] + ',' + punto[2]

        """Punto de llegada"""
        llegada = etapa.getLlegada()
        nuevoKML.addPlacemark('Meta', 'Llegada',
                              llegada[0], llegada[1], llegada[2],
                              'clampToGround', 'ff0000ff')  # rojo
        coordenadasRuta = coordenadasRuta + '\n' + llegada[0] + ',' + llegada[1] + ',' + llegada[2]

        """Línea de la ruta"""
        nuevoKML.addLineString(etapa.getNombre(), "1", "1",
                               coordenadasRuta, 'clampToGround',
                               'ff0000ff', "4")

        """Creación del archivo en formato KML"""
        nuevoKML.escribir(self.nombreArchivoKML)
        print("Creado el archivo: ", self.nombreArchivoKML)

    @staticmethod
    def main():
        """
        Programa principal
        """
        print(Xml2Kml.__doc__)

        nombreXML = "etapaEsquema.xml"
        nombreKML = "etapa.kml"

        """Los nombres de los archivos se pueden pasar como argumentos"""
        if len(sys.argv) > 1:
            nombreXML = sys.argv[1]
        if len(sys.argv) > 2:
            nombreKML = sys.argv[2]

        try:
            Xml2Kml(nombreXML, nombreKML).convertir()
        except IOError:
            print('No se encuentra el archivo ', nombreXML)
        except ET.ParseError:
            print("Error procesando el archivo XML = ", nombreXML)

if __name__ == "__main__":
    Xml2Kml.main()
