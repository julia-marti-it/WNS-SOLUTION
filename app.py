import re
import subprocess
import json
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
import requests
import math

class RecetasApp:

    def __init__(self):
        self.ruta_base = Path(__file__).parent
        self.recetas = self._parsear_recetas()
        self.precios_verduras = self._leer_verduleria()
        self.precios_carnes = self._leer_carnes()
    
    def _parsear_recetas(self):
        ruta_recetas = self.ruta_base / "inputs" / "Recetas.md"
        
        with open(ruta_recetas, 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        platos_raw = re.split(r'^# ', contenido, flags=re.MULTILINE)[1:]

        recetas = {}
        for plato_raw in platos_raw:
            lineas = plato_raw.split('\n')
            nombre_plato = lineas[0].strip()

            ingredientes = {}

            for linea in lineas[1:]:
                linea = linea.strip()
                if not linea:
                    continue

                # ✅ Condición directa: tiene número Y menos de 10 palabras
                tiene_numero = re.search(r'\d+(?:[.,]\d+)?', linea)

                # Agregamos esta condición por si en un futuro colocan instrucciones con números en ellas
                pocas_palabras = len(linea.split()) < 10

                if not (tiene_numero and pocas_palabras):
                    continue

                # Paso 1: Descartar prefijo de lista
                linea_sin_prefijo = re.sub(r'^[\-\*•]|^\w{1,2}[.)]\s*', '', linea).strip()
                
                # Paso 2: Extraer número
                match_num = re.search(r'(\d+(?:[.,]\d+)?)', linea_sin_prefijo)
                if not match_num:
                    continue

                cantidad_str = match_num.group(1).replace(',', '.')
                cantidad = float(cantidad_str)

                # Paso 3: Resto sin el número
                resto = linea_sin_prefijo[:match_num.start()] + linea_sin_prefijo[match_num.end():]

                # Paso 4: Detectar unidad y convertir
                match_unidad = re.search(r'\b(kg|g)\b', resto, re.IGNORECASE)
                if not match_unidad:
                    continue

                unidad = match_unidad.group(1).lower()
                if unidad == 'kg':
                    cantidad *= 1000

                nombre = re.sub(r'\b(kg|g)\b\s*de\s+|\b(kg|g)\b|:', '', resto, flags=re.IGNORECASE).strip(' ,.-:')
                if nombre:
                    ingredientes[nombre.lower()] = cantidad

            if ingredientes:
                recetas[nombre_plato] = ingredientes

        return recetas
    
    def _leer_verduleria(self):

        ruta_pdf = self.ruta_base / "inputs" / "verduleria.pdf"
        
        try:
            import PyPDF2
            precios = {}
            
            with open(ruta_pdf, 'rb') as archivo:
                lector = PyPDF2.PdfReader(archivo)
                
                for num_pagina in range(len(lector.pages)):
                    pagina = lector.pages[num_pagina]
                    texto = pagina.extract_text()
                    
                    # Buscar patrones: $XXXX (sin decimales o con puntos)
                    # Primero, buscar líneas que contengan precios
                    lineas = texto.split('\n')
                    for i, linea in enumerate(lineas):
                        # Buscar precios en formato "$XXXX"
                        
                        match_precio = re.search(r'\$(\d+(?:\.\d+)?)', linea)
                        if match_precio:
                            
                            precio_str = match_precio.group(1)
                            precio = float(precio_str.replace('.', ''))
                            
                            # Buscar el nombre de la verdura en la línea anterior
                            if i > 0:
                                verdura_line = lineas[i-1].strip()
                                verdura = verdura_line.replace(' ', '').lower()
                                if verdura:
                                    precios[verdura] = precio
            return precios 
        except Exception as e:
            print(f"Error al leer PDF: {e}")
            return {"error": f"No se encontró pudo leet verduleria"}
    
    def _leer_carnes(self):
        from openpyxl import load_workbook

        ruta_xlsx = self.ruta_base / "inputs" / "Carnes y Pescados.xlsx"

        try:
            wb = load_workbook(ruta_xlsx, data_only=True)
            ws = wb.active

            # --- Detectar pares de columnas (producto, precio) ---
            # Un "par válido" es una columna que tenga al menos una celda no-negrita con valor numérico a su derecha.
            # Paramos cuando encontramos 3 columnas seguidas sin ningún dato.

            max_col = ws.max_column
            columnas_vacias_consecutivas = 0
            pares = []  

            col = 1
            while col <= max_col:
                valores_col = [ws.cell(row=r, column=col).value for r in range(1, ws.max_row + 1)]
                tiene_datos = any(v is not None for v in valores_col)

                if not tiene_datos:
                    columnas_vacias_consecutivas += 1
                    if columnas_vacias_consecutivas >= 3:
                        break
                    col += 1
                    continue

                columnas_vacias_consecutivas = 0

                # Si la siguiente columna tiene valores numéricos es un par (producto, precio)
                if col + 1 <= max_col:
                    valores_sig = [ws.cell(row=r, column=col + 1).value for r in range(1, ws.max_row + 1)]
                    tiene_numericos = any(isinstance(v, (int, float)) for v in valores_sig)

                    if tiene_numericos:
                        pares.append((col, col + 1))
                        col += 2  # saltar las dos columnas del par
                        continue

                col += 1

            precios = {}

            for col_prod, col_precio in pares:
                for fila in ws.iter_rows(min_row=1, max_row=ws.max_row):
                    celda_prod  = fila[col_prod - 1]   
                    celda_precio = fila[col_precio - 1]

                    if (
                        celda_prod.value
                        and celda_precio.value is not None
                        and not celda_prod.font.bold
                    ):
                        try:
                            precio = float(
                                str(celda_precio.value)
                                .replace('$', '')
                                .replace('.', '')
                                .replace(',', '.')
                                .strip()
                            )
                            if precio > 0:
                                # Eliminar aclaraciones entre paréntesis del nombre
                                nombre = re.sub(r'\s*\([^)]*\)', '', str(celda_prod.value).strip()).lower()
                                precios[nombre] = precio
                        except (ValueError, TypeError):
                            pass

            return precios

        except Exception as e:
            print(f"Error al leer XLSX: {e}")
            return {"error": "No se pudo leer carnes"}
    
    def _redondear_a_multiplos_250g(self, gramos):
        
        unidades_250g = math.ceil(gramos / 250) 
        return unidades_250g * 250
    
    def _buscar_precio(self, ingrediente):
        ingrediente_lower = ingrediente.lower()
        
        ingredientes = {**self.precios_verduras, **self.precios_carnes}

        if ingrediente_lower in ingredientes:
            return ingredientes[ingrediente_lower]

        return None
    
    def obtener_cotizacion_usd(self, fecha_str):
        """
        Obtiene la cotización del USD en ARS para una fecha específica.
        fecha_str debe estar en formato YYYY-MM-DD.
        """
        try:
            url = f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@{fecha_str}/v1/currencies/usd.json"
            respuesta = requests.get(url, timeout=5)
            respuesta.raise_for_status()
            datos = respuesta.json()
            
            # Navegar en la estructura JSON: usd -> ars
            if 'usd' in datos and 'ars' in datos['usd']:
                return datos['usd']['ars']
            else:
                return None
        except Exception as e:
            print(f"Error al obtener cotización: {e}")
            return None
    
    def calcular_costo_receta(self, nombre_plato, fecha_str):
        """
        Calcula el costo total de una receta para una fecha específica.
        
        Retorna un diccionario con:
        - costo_ars: Costo en pesos argentinos
        - costo_usd: Costo en dólares
        - cotizacion_usd: Cotización utilizada
        - detalle: Desglose de costos por ingrediente
        """
        
        # Validar que el plato existe
        if nombre_plato not in self.recetas:
            return {"error": f"Plato '{nombre_plato}' no encontrado"}
        
        # Validar fecha (debe estar dentro de los últimos 30 días)
        fecha_obj = datetime.strptime(fecha_str, '%Y-%m-%d')
        hoy = datetime.now()
        diferencia = (hoy - fecha_obj).days
        
        if diferencia < 0:
            return {"error": "La fecha no puede ser en el futuro"}
        if diferencia > 30:
            return {"error": "La fecha debe estar dentro de los últimos 30 días"}
        
        # Obtener cotización
        cotizacion = self.obtener_cotizacion_usd(fecha_str)
        if not cotizacion:
            return {"error": f"No se pudo obtener la cotización para {fecha_str}"}
        
        # Calcular costo por ingrediente
        costo_total_ars = 0
        detalle = {}
        
        ingredientes = self.recetas[nombre_plato]
        for ingrediente, gramos in ingredientes.items():
            precio_por_kg = self._buscar_precio(ingrediente)
            
            if precio_por_kg is None:
                return {"error": f"No se encontró precio para '{ingrediente}'"}
            
            # Redondear a múltiplos de 250g
            gramos_redondeados = self._redondear_a_multiplos_250g(gramos)
            
            # Calcular costo: (gramos redondeados / 1000) * precio por kg
            kg_a_comprar = gramos_redondeados / 1000
            costo_ingrediente = kg_a_comprar * precio_por_kg
            
            costo_total_ars += costo_ingrediente
            detalle[ingrediente] = {
                'gramos_solicitados': gramos,
                'gramos_a_comprar': gramos_redondeados,
                'kg_a_comprar': kg_a_comprar,
                'precio_por_kg': precio_por_kg,
                'costo_ars': costo_ingrediente
            }
        
        # Convertir a USD
        costo_total_usd = costo_total_ars / cotizacion
        
        return {
            'exito': True,
            'plato': nombre_plato,
            'fecha': fecha_str,
            'costo_ars': round(costo_total_ars, 2),
            'costo_usd': round(costo_total_usd, 2),
            'cotizacion_usd': round(cotizacion, 2),
            'detalle': detalle
        }
    
    def listar_platos(self):
        """Retorna la lista de platos disponibles"""
        return list(self.recetas.keys())
    

if __name__ == '__main__':
    # Prueba básica
    app = RecetasApp()
    print("Platos disponibles:")
    for plato in app.listar_platos():
        print(f"  - {plato}")
    
    # Ejemplo: calcular costo de un plato
    plato_test = app.listar_platos()[0] if app.listar_platos() else None
    if plato_test:
        resultado = app.calcular_costo_receta(plato_test, '2026-03-19')
        print(f"\nEjemplo - {plato_test}:")
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
