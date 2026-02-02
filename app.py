from flask import Flask, render_template, request, jsonify, redirect, url_for
from models import db, Farmer, CropAssignment
from sqlalchemy.orm import joinedload
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///farm_easy.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'dev_key_farm_easy'

db.init_app(app)

# Ensure data directory exists for sqlite
if not os.path.exists('instance'):
    os.makedirs('instance')

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    farmer_count = Farmer.query.count()
    active_crops = CropAssignment.query.count()
    weather_alerts = 2 # Mock for now
    
    # Fetch recent activities (Real Data)
    recent_farmers = Farmer.query.order_by(Farmer.created_at.desc()).limit(10).all()
    recent_crops = CropAssignment.query.options(joinedload(CropAssignment.farmer)).order_by(CropAssignment.created_at.desc()).limit(10).all()
    
    activity_list = []
    
    for f in recent_farmers:
        # Use created_at if available, else fallback
        date_str = f.created_at.strftime('%Y-%m-%d %H:%M') if f.created_at else 'Recent'
        timestamp = f.created_at if f.created_at else datetime.min
        
        activity_list.append({
            'type': 'farmer',
            'name': f.name_en,
            'action': 'Joined the platform',
            'date': date_str,
            'timestamp': timestamp,
            'id': f.id
        })
        
    for c in recent_crops:
        farmer = c.farmer
        if farmer:
            # Prefer precise created_at, fallback to start_date which is just Date
            ts = c.created_at if c.created_at else datetime.combine(c.start_date, datetime.min.time())
            date_str = ts.strftime('%Y-%m-%d %H:%M')
            
            activity_list.append({
                'type': 'crop',
                'name': farmer.name_en,
                'action': f"Assigned {c.crop_name}",
                'date': date_str,
                'timestamp': ts,
                'id': c.id
            })
            
    # Sort combined list by timestamp descending
    activity_list.sort(key=lambda x: x['timestamp'], reverse=True)
    
    # Slice to top 8
    activities = activity_list[:8]
    activities = activities[:8]
    
    return render_template('dashboard.html', farmers=farmer_count, crops=active_crops, alerts=weather_alerts, activities=activities)

@app.route('/assign_crop', methods=['POST'])
def assign_crop():
    farmer_id = request.form.get('farmer_id')
    crop_name = request.form.get('crop_name')
    
    if farmer_id and crop_name:
        new_assignment = CropAssignment(
            farmer_id=farmer_id, 
            crop_name=crop_name, 
            decision_source='AI Recommendation'
        )
        db.session.add(new_assignment)
        db.session.commit()
    
    return redirect(url_for('dashboard'))

@app.route('/farmers', methods=['GET', 'POST'])
def manage_farmers():
    if request.method == 'POST':
        farmer_id = request.form.get('farmer_id') # Hidden PDF for edit
        name_en = request.form['name_en']
        name_te = request.form.get('name_te', '')
        phone = request.form['phone']
        lat = float(request.form['lat'])
        lon = float(request.form['lon'])
        area = float(request.form['area'])
        soil_type = request.form.get('soil_type', '')
        address = request.form.get('address', '') # Changed from irrigation

        if farmer_id:
            # Update existing
            farmer = Farmer.query.get(farmer_id)
            if farmer:
                farmer.name_en = name_en
                farmer.name_te = name_te
                farmer.phone = phone
                farmer.location_lat = lat
                farmer.location_lon = lon
                farmer.total_land_area = area
                farmer.soil_type = soil_type
                farmer.address = address
        else:
            # Create new
            new_farmer = Farmer(name_en=name_en, name_te=name_te, phone=phone, 
                               location_lat=lat, location_lon=lon, total_land_area=area,
                               soil_type=soil_type, address=address)
            db.session.add(new_farmer)
        
        db.session.commit()
        return redirect(url_for('manage_farmers'))
    
    farmers = Farmer.query.all()
    return render_template('farmers.html', farmers=farmers)

@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    farmers = Farmer.query.all()
    
    if request.method == 'POST':
        farmer_id = request.form['farmer_id']
        farmer = Farmer.query.get(farmer_id)
        lang = request.form.get('lang', 'en')
        
        # 1. Fetch Soil Data
        from services import AIService, DemandService, AudioService
        soil_data = AIService.get_soil_data(farmer.location_lat, farmer.location_lon)
        
        # 2. Run Algo (Demand)
        top_crops = DemandService.get_top_crops_by_demand()
        best_crop = top_crops[0]['name']
        
        # 3. Generate Recommendation Text
        rec_text = AIService.get_recommendation_text(soil_data, best_crop, lang)
        
        # 4. Minimize Latency: Generate Audio
        audio_file = AudioService.generate_audio(rec_text, lang)
        
        return render_template('prediction.html', 
                             farmers=farmers,
                             result=True,
                             farmer=farmer,
                             soil=soil_data,
                             top_crops=top_crops,
                             rec_text=rec_text,
                             audio_file=audio_file,
                             selected_lang=lang)

    return render_template('prediction.html', farmers=farmers, result=False)

@app.route('/weather')
def weather():
    # Default to Tuni/Hyderabad or first farmer
    # Using fixed coords for "Tuni" as per request context implication or fallback
    lat, lon = 17.3573, 82.5443 # Tuni coordinates
    
    from services import WeatherService
    weather_data = WeatherService.get_weather(lat, lon)
    
    # Mocking forecast data for visual completeness since free API is limited
    return render_template('weather.html', weather=weather_data)

if __name__ == '__main__':
    app.run(debug=True)
