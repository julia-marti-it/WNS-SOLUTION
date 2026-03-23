# Usar imagen base de Python
FROM python:3.10-slim

# Establecer directorio de trabajo
WORKDIR /app

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar archivos de la aplicación
COPY app.py .
COPY web_app.py .
COPY templates/ templates/
COPY inputs/ inputs/

# Exponer puerto
EXPOSE 5000

# Comando para ejecutar la aplicación
CMD ["python", "web_app.py"]
