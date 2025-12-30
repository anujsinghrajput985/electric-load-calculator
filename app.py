from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy

# Flask app initialize karo
app = Flask(__name__)

# Database configuration
# 'YOUR_PASSWORD' ko apne PostgreSQL password se replace karo
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:14581100@localhost:5432/load_calculator_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Database initialize karo
db = SQLAlchemy(app)

# Appliance table ka structure (Model)
class Appliance(db.Model):
    __tablename__ = 'appliances'
    
    id = db.Column(db.Integer, primary_key=True)  # Auto-increment ID
    name = db.Column(db.String(100), nullable=False)  # Appliance ka naam
    watt = db.Column(db.Integer, nullable=False)  # Power in watts
    quantity = db.Column(db.Integer, nullable=False)  # Kitni quantity
    
    def __repr__(self):
        return f'<Appliance {self.name}>'

# Database mein table banao
with app.app_context():
    db.create_all()

# Route 1: Home page
@app.route('/')
def home():
    return render_template('index.html')

# Route 2: Appliance add karne ke liye
@app.route('/add-appliance', methods=['POST'])
def add_appliance():
    try:
        # Frontend se data lao
        data = request.get_json()
        name = data.get('name')
        watt = data.get('watt')
        quantity = data.get('quantity')
        
        # Check karo sab fields filled hain
        if not name or not watt or not quantity:
            return jsonify({'error': 'Sab fields required hain'}), 400
        
        # Naya appliance object banao
        new_appliance = Appliance(
            name=name,
            watt=int(watt),
            quantity=int(quantity)
        )
        
        # Database mein save karo
        db.session.add(new_appliance)
        db.session.commit()
        
        return jsonify({'message': 'Appliance successfully add ho gaya!'}), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Route 3: Total load calculate karne ke liye
@app.route('/total-load', methods=['GET'])
def total_load():
    try:
        # Database se sab appliances lao
        appliances = Appliance.query.all()
        
        # Total load calculate karo: watt × quantity
        total = 0
        appliance_list = []
        
        for appliance in appliances:
            load = appliance.watt * appliance.quantity
            total += load
            appliance_list.append({
                'id': appliance.id,  # ID bhi bhejo (delete ke liye chahiye)
                'name': appliance.name,
                'watt': appliance.watt,
                'quantity': appliance.quantity,
                'load': load
            })
        
        return jsonify({
            'total_load': total,
            'appliances': appliance_list
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Route 4: Appliance delete karne ke liye (NEW!)
@app.route('/delete-appliance/<int:id>', methods=['DELETE'])
def delete_appliance(id):
    try:
        # ID se appliance dhundo database mein
        appliance = Appliance.query.get(id)
        
        # Agar appliance nahi mila
        if not appliance:
            return jsonify({'error': 'Appliance nahi mila'}), 404
        
        # Appliance delete karo
        db.session.delete(appliance)
        db.session.commit()
        
        return jsonify({'message': 'Appliance successfully delete ho gaya!'}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# App run karo
if __name__ == '__main__':
    app.run(debug=True)
