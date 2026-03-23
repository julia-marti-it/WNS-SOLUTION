from flask import Flask, render_template, request, jsonify
from app import RecetasApp
import json

app_flask = Flask(__name__)
app_recetas = RecetasApp()

@app_flask.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app_flask.route('/api/platos')
def get_platos():
    """API: Obtener lista de platos disponibles"""
    platos = app_recetas.listar_platos()
    return jsonify({'platos': platos})

@app_flask.route('/api/calcular', methods=['POST'])
def calcular_costo():
    """API: Calcular costo de una receta"""
    datos = request.get_json()
    plato = datos.get('plato')
    fecha = datos.get('fecha')
    
    if not plato or not fecha:
        return jsonify({'error': 'Debe proporcionar plato y fecha'}), 400
    
    resultado = app_recetas.calcular_costo_receta(plato, fecha)
    return jsonify(resultado)

if __name__ == '__main__':
    app_flask.run(host='0.0.0.0', port=5000, debug=True)
