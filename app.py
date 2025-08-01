from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from rag import scrape_data, generate_response
import os

app = Flask(__name__, static_folder='dist')
CORS(app)

@app.route('/api/travel-guide', methods=['POST'])
def get_travel_guide():
    try:
        data = request.get_json()
        place_name = data.get('place')
        
        if not place_name:
            return jsonify({'error': 'Place name is required'}), 400

        # Get information about the place
        scraped_text = scrape_data(place_name)
        
        if not scraped_text:
            return jsonify({'error': f'No information found for "{place_name}"'}), 404

        # Generate the travel guide
        prompt = f"Using the following information about {place_name}:\n\n{scraped_text}"
        response = generate_response(prompt)
        
        return jsonify({
            'place': place_name,
            'guide': response
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)