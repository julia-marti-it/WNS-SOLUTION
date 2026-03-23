```
┌─────────────────────────────────────────────────────────────┐
│     CALCULADOR DE COSTOS DE RECETAS ARGENTINAS              │
│     Solución Desafío Técnico WNS Asociados                  │
│                                                             │
│     Fecha: 20 de Marzo de 2026                              │
└─────────────────────────────────────────────────────────────┘
```

# WNS DESAFÍO TÉCNICO

## 📋 ARCHIVOS CREADOS

### 🔧 Código Principal
- **`app.py`** - Lógica de la aplicación (Python puro)
- **`web_app.py`** - Servidor web (Flask)
- **`templates/index.html`** - Interfaz web (HTML + CSS + JavaScript)

### 🐳 Deployment
- **`Dockerfile`** - Para ejecutar con Docker
- **`docker-compose.yml`** - Orquestación Docker
- **`requirements.txt`** - Dependencias Python

### 🧪 Testing 
- **`check_test.py`** - Pruebas unitarias básicas
- **`pruebas_exahustivas.py`** - Herramienta de diagnóstico

### ⚙️ Configuració
- **`.env.example`** - Variables de entorno de ejemplo



### 🐳 Ejecución con Docker

**Requisitos previos:**
- Docker instalado
- Docker Compose instalado

**Comandos para ejecutar:**

```bash
# 1. Construir la imagen
docker build -t calculador-recetas .

# 2. Ejecutar el contenedor
docker run -p 5000:5000 calculador-recetas

# O usando Docker Compose (recomendado):
docker-compose up --build
```

**Acceder:**
- Abre tu navegador en `http://localhost:5000`
- La aplicación estará lista para usar

**Detener:**
```bash
# Con Docker Compose:
docker-compose down

# Con Docker solo:
docker stop <container_id>
```
---

## 🎯 CÓMO USAR

### Interfaz Web  ✨

**Funciona así:**
1. Selecciona un plato argentino
2. Elige una fecha (últimos 30 días)
3. Haz clic en "Calcular Costo"
4. Ve el costo en ARS y USD con desglose de ingredientes

## 📊 LO QUE LA SOLUCIÓN HACE

✅ **Parsea recetas** del archivo Markdown (10 platos)
✅ **Lee precios** desde PDF (verduras) y XLSX (carnes/pescados)
✅ **Redondea correctamente** a múltiplos de 250g
✅ **Obtiene cotización USD** de API pública
✅ **Valida fechas** (solo últimos 30 días)
✅ **Calcula el costo total** en Pesos y Dólares
✅ **Muestra desglose** detallado por ingrediente



## 🛠️ Decisiones de Implementación

### 1. Arquitectura
| Componente | Tecnología |
|-----------|-----------|
| **Backend** | Python 3 |
| **Web Framework** | Flask |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Lectura de datos** | Pandas, PyPDF2 |
| **API** | Requests (curl HTTP) |
| **Containerización** | Docker |


### 2. Parseo de Recetas
- Detecto que todas las recetas empiezan con una línea con '^# ' y la primer linea es el nombre
- Decido seleccionar a los ingredientes a partir de ser "líneas que contienen números", sumamos la condición de que tengan menos de 10 palabras por si en un futuro nos dan una preparación que incluya números. 
Previamente barajé hacerlo identificando cuando comienza el listado de ingredientes y cuando termina usando palabras clave (lista/ingredientes vs instrucciones/preparaciones), donde el riesgo que corremos es que nos pasen palabras diferentes para describir estas divisiones. 
Luego lo encaré usando como regla para identificar el comienzo y el final del listado que la línea comience con un "#" (sabiendo que ya previamente en el Split desaparecieron los "# " de los nombres de las recetas), pero acá correríamos el riesgo de que nos inviertan el orden primero pasándonos la preparación y luego el listado de ingredientes. Me pareció menos probable que nos pasen una descripción menor a 10 palabras que incluya un número, y de por si identifica mejor la abstracción del listado de ingredientes que se quiere ingresar.
- Una vez tengo la línea del ingrediente primero le saco el prefijo, luego extraigo el número, y de lo que me queda extraigo la unidad.
- De ser kg lo convierto, tomo la decisión de guardar todo en gramos porque me pareció más prolijo de mostrar desde el front.
- Luego lo limpio del prefijo "de" seguido de una unidad y de los posibles signos de puntuaciones para guardar el nombre.


### 3. Manejador de Precios
Implementé dos funciones de lectura:
- `_leer_verduleria()`: 
* Lee PDF usando PyPDF2
* Identifico los precios con el formato "$XXXX"
* Identifico que la linea anterior lleva el nombre, quito posibles espacios en el medio
 
- `_leer_carnes()`: Lee XLSX usando Pandas
* Leemos  como  "par válido" cuando hay una columna que tenga al menos una celda no-negrita con valor numérico a su derecha.
* Paramos de buscar cuando encontramos 3 columnas seguidas sin ningún dato, por si en un futuro suman mas columnas con tipos de carnes
* Elimino posibles aclaraciones hechas con paréntesis 


### 4. Redondeo a 250g
Utilizo la función math.ceil que redondea, pero también se podría haber implementado la lógica: `múltiplo_superior = (gramos + 249) // 250 * 250`


### 5. Cotización del Dólar
Uso de la API: `https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@[FECHA]/v1/currencies/usd.json`

- Validación de fechas (máximo 30 días atrás)
- Manejo de errores de red
- Respuesta en JSON con estructura: `{ usd: { ars: 1200.00 } }`

**Razón**: API pública, confiable y sin requerimientos de autenticación.

## 📦 Dependencias

```
pandas==2.0.3          # Lectura de archivos Excel
openpyxl==3.1.2        # Motor para pandas leer XLSX
PyPDF2==3.0.1          # Lectura de archivos PDF
requests==2.31.0       # Cliente HTTP para API de cotización
Flask==2.3.2           # Framework web
```

## 💡 Fortalezas de la Solución

1. **Robustez**: Parseo flexible que maneja múltiples formatos de entrada
2. **Escalabilidad**: Fácil agregar nuevas recetas o ingredientes editando los archivos de entrada
3. **UX**: Interfaz intuitiva con validaciones en tiempo real
4. **Mantenibilidad**: Código limpio, comentado y bien estructurado

## ⚠️ Limitaciones Actuales

1. **Dependencia de archivos locales** Solo funciona con archivos locales específicos
2. **API de cotización**: Depende de conexión a internet; si falla, se rechaza el cálculo
3. **Archivos de entrada**: No valida que los precios sean correctos o completos
4. **Base de datos**: Actualmente no usa base de datos (todo en memoria), los archivos se leen cada vez que se abre la app

_________________________________________________________________________

## 📈 Propuestas de Escalabilidad y Deployment

 En caso de que se desee escalarla o desplegarla más allá de un entorno local dejariamos de usar el servidor Flask actual que es solo para desarrollo, podríamos usar Django como una opción. Implementaría el uso de una Base de Datos, los archivos se leerían una única vez y se almacenarían, se podría también guardar un histórico de las cotizaciones y tener índices en columnas de búsqueda frecuente. Almacenaría el valor del dólar obtenido de la API en la bd para evitar consultas repetidas a la API externa (que pueden ser lentas, tener límites de tasa o costos asociados). Usaría Redis para cache de cotizaciones y precios (5 min de TTL). Sumaría manejo de concurrencia y rate limiting por IP.
 Se podría hacer una separación en microservicios: API, procesamiento de archivos, cálculo de costos. Y como futuras funcionalidades se agregaría filtros por tipo de ingrediente (vegetariano, sin TACC, etc.) y la opción de exportar presupuestos a PDF.





