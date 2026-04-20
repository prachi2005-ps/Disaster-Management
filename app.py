from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql://root:root123@localhost/disaster_management')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'user'

class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    contact = db.Column(db.String(20), nullable=False)

class RationShop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    contact = db.Column(db.String(20), nullable=False)

class Volunteer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    skills = db.Column(db.String(200), nullable=False)
    availability = db.Column(db.Boolean, default=True)

class Disaster(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # flood, earthquake, fire, etc.
    location = db.Column(db.String(200), nullable=False)
    severity = db.Column(db.String(20), nullable=False)  # low, medium, high, critical
    date_reported = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # active, resolved
    description = db.Column(db.Text)

class EmergencyContact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)  # fire, police, ambulance, etc.
    contact = db.Column(db.String(20), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    
class ResourceRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    resource_type = db.Column(db.String(50), nullable=False)  # medical, food, shelter, etc.
    quantity = db.Column(db.Integer, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # pending, approved, delivered
    requestor_name = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(20), nullable=False)
    date_requested = db.Column(db.DateTime, nullable=False)
    description = db.Column(db.Text)


def seed_dummy_data():
    if Hospital.query.count() == 0:
        db.session.add_all([
            Hospital(name='AIIMS Bhubaneswar', location='Bhubaneswar, Odisha', capacity=650, contact='06742479999'),
            Hospital(name='District Hospital Wayanad', location='Kalpetta, Kerala', capacity=420, contact='04936202611'),
            Hospital(name='Guwahati Medical College Hospital', location='Guwahati, Assam', capacity=900, contact='03612766079'),
        ])

    if RationShop.query.count() == 0:
        db.session.add_all([
            RationShop(name='Civil Supplies Depot Aluva', location='Aluva, Kerala', stock=1800, contact='04842621015'),
            RationShop(name='Relief Supply Centre Silchar', location='Silchar, Assam', stock=2400, contact='03842222314'),
            RationShop(name='PDS Hub Puri', location='Puri, Odisha', stock=1500, contact='06752220118'),
        ])

    if Volunteer.query.count() == 0:
        db.session.add_all([
            Volunteer(name='Ananya Sharma', contact='9876543210', skills='First aid, crowd management, shelter support', availability=True),
            Volunteer(name='Rahul Nair', contact='9895123412', skills='Boat rescue, logistics coordination, food distribution', availability=True),
            Volunteer(name='Priyanka Das', contact='9435012345', skills='Medical triage, emergency counselling, data entry', availability=False),
        ])

    if Disaster.query.count() == 0:
        db.session.add_all([
            Disaster(
                name='Brahmaputra Flood Alert',
                type='flood',
                location='Dibrugarh, Assam',
                severity='high',
                date_reported=datetime.now() - timedelta(days=2),
                status='active',
                description='Rising river levels have affected low-lying villages and evacuation support is ongoing.'
            ),
            Disaster(
                name='Cyclone Relief Operations',
                type='cyclone',
                location='Puri, Odisha',
                severity='critical',
                date_reported=datetime.now() - timedelta(days=5),
                status='active',
                description='Power restoration and temporary shelter operations are active across coastal wards.'
            ),
            Disaster(
                name='Landslide Recovery Mission',
                type='landslide',
                location='Wayanad, Kerala',
                severity='medium',
                date_reported=datetime.now() - timedelta(days=9),
                status='resolved',
                description='Road clearance completed and most displaced families have returned from relief camps.'
            ),
        ])

    if EmergencyContact.query.count() == 0:
        db.session.add_all([
            EmergencyContact(name='Odisha State Emergency Operations Centre', department='Disaster Response', contact='06742536000', location='Bhubaneswar, Odisha'),
            EmergencyContact(name='Kerala Fire and Rescue Control Room', department='Fire and Rescue', contact='101', location='Thiruvananthapuram, Kerala'),
            EmergencyContact(name='Assam State Disaster Management Authority', department='Flood Control', contact='1070', location='Guwahati, Assam'),
        ])

    if ResourceRequest.query.count() == 0:
        db.session.add_all([
            ResourceRequest(
                resource_type='medical kits',
                quantity=120,
                location='Relief Camp 4, Dibrugarh, Assam',
                status='pending',
                requestor_name='District Control Room',
                contact='03732314567',
                date_requested=datetime.now() - timedelta(hours=10),
                description='Urgency: high\nNeed trauma kits, ORS, and antibiotics for flood-affected families.'
            ),
            ResourceRequest(
                resource_type='dry ration packs',
                quantity=350,
                location='Municipal Shelter, Puri, Odisha',
                status='approved',
                requestor_name='Camp Coordinator',
                contact='06752299881',
                date_requested=datetime.now() - timedelta(days=1, hours=3),
                description='Urgency: high\nRice, dal, baby food, and bottled water required for cyclone shelter residents.'
            ),
            ResourceRequest(
                resource_type='blankets',
                quantity=200,
                location='Community Hall, Wayanad, Kerala',
                status='delivered',
                requestor_name='Village Officer',
                contact='04936255210',
                date_requested=datetime.now() - timedelta(days=3),
                description='Urgency: routine\nDelivered for families displaced during landslide recovery operations.'
            ),
        ])

    db.session.commit()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        selected_role = request.form.get('role', 'user')
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            if user.role != selected_role:
                flash(f'This account is not registered as {selected_role}.')
            else:
                login_user(user)
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Check if passwords match
        if password != confirm_password:
            flash('Passwords do not match')
            return render_template('register.html')
            
        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists')
            return render_template('register.html')
            
        # Create new user (default role is 'user')
        new_user = User(
            username=username,
            password_hash=generate_password_hash(password),
            role='user'
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        # Get statistics for admin dashboard
        hospitals_count = Hospital.query.count()
        shops_count = RationShop.query.count()
        volunteers_count = Volunteer.query.count()
        active_disasters = Disaster.query.filter_by(status='active').count()
        
        # Get recent disasters
        recent_disasters = Disaster.query.order_by(Disaster.date_reported.desc()).limit(5).all()
        
        # Get pending resource requests
        pending_requests = ResourceRequest.query.filter_by(status='pending').order_by(ResourceRequest.date_requested.desc()).limit(5).all()
        
        return render_template('admin_dashboard.html', 
                              hospitals_count=hospitals_count, 
                              shops_count=shops_count,
                              volunteers_count=volunteers_count,
                              active_disasters=active_disasters,
                              recent_disasters=recent_disasters,
                              pending_requests=pending_requests)
    
    # For regular users
    return render_template('user_dashboard.html')

@app.route('/hospitals')
@login_required
def hospitals():
    hospitals = Hospital.query.all()
    return render_template('hospitals.html', hospitals=hospitals)


@app.route('/add_hospital', methods=['GET', 'POST'])
@login_required
def add_hospital():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        location = (request.form.get('location') or '').strip()
        contact = (request.form.get('contact') or '').strip()

        try:
            capacity = int(request.form.get('capacity', 0))
        except (TypeError, ValueError):
            capacity = 0

        if not name or not location or not contact or capacity < 1:
            flash('Please enter hospital name, location, contact, and a valid bed capacity.')
            return render_template('add_hospital.html')

        if len(name) > 100 or len(location) > 200 or len(contact) > 20:
            flash('Hospital details exceed the allowed length.')
            return render_template('add_hospital.html')

        new_hospital = Hospital(
            name=name,
            location=location,
            capacity=capacity,
            contact=contact
        )
        db.session.add(new_hospital)
        db.session.commit()
        flash('Hospital added successfully!')
        return redirect(url_for('hospitals'))

    return render_template('add_hospital.html')

@app.route('/ration_shops')
@login_required
def ration_shops():
    shops = RationShop.query.all()
    return render_template('ration_shops.html', shops=shops)


@app.route('/add_ration_shop', methods=['GET', 'POST'])
@login_required
def add_ration_shop():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        location = (request.form.get('location') or '').strip()
        contact = (request.form.get('contact') or '').strip()

        try:
            stock = int(request.form.get('stock', 0))
        except (TypeError, ValueError):
            stock = -1

        if not name or not location or not contact or stock < 0:
            flash('Please enter ration shop name, location, contact, and a valid stock amount.')
            return render_template('add_ration_shop.html')

        if len(name) > 100 or len(location) > 200 or len(contact) > 20:
            flash('Ration shop details exceed the allowed length.')
            return render_template('add_ration_shop.html')

        new_shop = RationShop(
            name=name,
            location=location,
            stock=stock,
            contact=contact
        )
        db.session.add(new_shop)
        db.session.commit()
        flash('Ration shop added successfully!')
        return redirect(url_for('ration_shops'))

    return render_template('add_ration_shop.html')

@app.route('/volunteers')
@login_required
def volunteers():
    volunteers = Volunteer.query.all()
    return render_template('volunteers.html', volunteers=volunteers)


@app.route('/add_volunteer', methods=['GET', 'POST'])
@login_required
def add_volunteer():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        contact = (request.form.get('contact') or '').strip()
        skills = (request.form.get('skills') or '').strip()
        availability_raw = request.form.get('availability', 'available')
        availability = availability_raw == 'available'

        if not name or not contact or not skills:
            flash('Please enter volunteer name, contact, and skills.')
            return render_template('add_volunteer.html')

        if len(name) > 100 or len(contact) > 20 or len(skills) > 200:
            flash('Volunteer details exceed the allowed length.')
            return render_template('add_volunteer.html')

        new_volunteer = Volunteer(
            name=name,
            contact=contact,
            skills=skills,
            availability=availability
        )
        db.session.add(new_volunteer)
        db.session.commit()
        flash('Volunteer added successfully!')
        return redirect(url_for('volunteers'))

    return render_template('add_volunteer.html')


@app.route('/volunteer/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_volunteer(id):
    volunteer = Volunteer.query.get_or_404(id)

    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        contact = (request.form.get('contact') or '').strip()
        skills = (request.form.get('skills') or '').strip()
        availability_raw = request.form.get('availability', 'available')
        availability = availability_raw == 'available'

        if not name or not contact or not skills:
            flash('Please enter volunteer name, contact, and skills.')
            return render_template('edit_volunteer.html', volunteer=volunteer)

        if len(name) > 100 or len(contact) > 20 or len(skills) > 200:
            flash('Volunteer details exceed the allowed length.')
            return render_template('edit_volunteer.html', volunteer=volunteer)

        volunteer.name = name
        volunteer.contact = contact
        volunteer.skills = skills
        volunteer.availability = availability
        db.session.commit()
        flash('Volunteer updated successfully!')
        return redirect(url_for('volunteers'))

    return render_template('edit_volunteer.html', volunteer=volunteer)


@app.route('/volunteer/<int:id>/delete', methods=['POST'])
@login_required
def delete_volunteer(id):
    volunteer = Volunteer.query.get_or_404(id)
    volunteer_name = volunteer.name
    db.session.delete(volunteer)
    db.session.commit()
    flash(f'Volunteer "{volunteer_name}" deleted successfully.')
    return redirect(url_for('volunteers'))

@app.route('/disasters')
@login_required
def disasters():
    disasters = Disaster.query.all()
    return render_template('disasters.html', disasters=disasters)

@app.route('/disaster/<int:id>/resolve', methods=['POST'])
@login_required
def resolve_disaster(id):
    if current_user.role != 'admin':
        flash('Only administrators can resolve disasters.')
        return redirect(url_for('disasters'))
    
    disaster = Disaster.query.get_or_404(id)
    disaster.status = 'resolved'
    db.session.commit()
    flash(f'Disaster "{disaster.name}" has been marked as resolved.')
    return redirect(url_for('disasters'))

@app.route('/disaster/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_disaster(id):
    if current_user.role != 'admin':
        flash('Only administrators can edit disasters.')
        return redirect(url_for('disasters'))
    
    disaster = Disaster.query.get_or_404(id)
    
    if request.method == 'POST':
        disaster.name = request.form.get('name')
        disaster.type = request.form.get('type')
        disaster.location = request.form.get('location')
        disaster.severity = request.form.get('severity')
        disaster.description = request.form.get('description')
        
        db.session.commit()
        flash(f'Disaster "{disaster.name}" has been updated successfully.')
        return redirect(url_for('disasters'))
    
    return render_template('edit_disaster.html', disaster=disaster)

@app.route('/disaster/<int:id>/delete', methods=['POST'])
@login_required
def delete_disaster(id):
    if current_user.role != 'admin':
        flash('Only administrators can delete disasters.')
        return redirect(url_for('disasters'))
    
    disaster = Disaster.query.get_or_404(id)
    name = disaster.name
    db.session.delete(disaster)
    db.session.commit()
    flash(f'Disaster "{name}" has been deleted successfully.')
    return redirect(url_for('disasters'))

@app.route('/add_disaster', methods=['GET', 'POST'])
@login_required
def add_disaster():
    if request.method == 'POST':
        name = (request.form.get('name') or '').strip()
        loc = (request.form.get('location') or '').strip()
        dtype = request.form.get('type')
        severity = request.form.get('severity')
        if not name or not dtype or not loc or not severity:
            flash('Please complete incident title, type, location, and severity.')
            return render_template('add_disaster.html')
        raw_status = request.form.get('status') or 'active'
        status = raw_status if raw_status in ('active', 'resolved') else 'active'
        new_disaster = Disaster(
            name=name,
            type=dtype,
            location=loc,
            severity=severity,
            date_reported=datetime.now(),
            status=status,
            description=(request.form.get('description') or '').strip() or None
        )
        db.session.add(new_disaster)
        db.session.commit()
        flash('Disaster reported successfully!')
        return redirect(url_for('disasters'))
    return render_template('add_disaster.html')

@app.route('/emergency_contacts')
@login_required
def emergency_contacts():
    contacts = EmergencyContact.query.all()
    return render_template('emergency_contacts.html', contacts=contacts)

@app.route('/resource_requests')
@login_required
def resource_requests():
    requests = ResourceRequest.query.all()
    return render_template('resource_requests.html', requests=requests)

@app.route('/resource_request/<int:id>/approve', methods=['POST'])
@login_required
def approve_resource_request(id):
    if current_user.role != 'admin':
        flash('Only administrators can approve resource requests.')
        return redirect(url_for('resource_requests'))
    
    request = ResourceRequest.query.get_or_404(id)
    request.status = 'approved'
    db.session.commit()
    flash(f'Resource request has been approved.')
    return redirect(url_for('resource_requests'))

@app.route('/resource_request/<int:id>/deliver', methods=['POST'])
@login_required
def deliver_resource_request(id):
    if current_user.role != 'admin':
        flash('Only administrators can mark resource requests as delivered.')
        return redirect(url_for('resource_requests'))
    
    request = ResourceRequest.query.get_or_404(id)
    request.status = 'delivered'
    db.session.commit()
    flash(f'Resource request has been marked as delivered.')
    return redirect(url_for('resource_requests'))

@app.route('/add_resource_request', methods=['GET', 'POST'])
@login_required
def add_resource_request():
    if request.method == 'POST':
        urgency = request.form.get('urgency', 'routine')
        desc = (request.form.get('description') or '').strip()
        if urgency:
            desc = f"Urgency: {urgency}\n{desc}".strip()
        try:
            qty = int(request.form.get('quantity', 0))
        except (TypeError, ValueError):
            qty = 0
        if qty < 1:
            flash('Please enter a valid quantity (at least 1).')
            return render_template('add_resource_request.html')
        new_request = ResourceRequest(
            resource_type=request.form.get('resource_type'),
            quantity=qty,
            location=request.form.get('location'),
            status='pending',
            requestor_name=request.form.get('requestor_name'),
            contact=request.form.get('contact'),
            date_requested=datetime.now(),
            description=desc or None
        )
        db.session.add(new_request)
        db.session.commit()
        flash('Resource request submitted successfully!')
        return redirect(url_for('resource_requests'))
    return render_template('add_resource_request.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create default admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin_user = User(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print('Default admin user created')

        seed_dummy_data()
            
    app.run(debug=True, port=8080) 
