from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Конфіг
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ======= Моделі =======
class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    last_name = db.Column(db.String(100), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    birth_date = db.Column(db.Date, nullable=False)
    address = db.Column(db.String(200), nullable=False)

class Category(db.Model):
    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)

class Examination(db.Model):
    exam_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.category_id'), nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), nullable=False)
    exam_date = db.Column(db.Date, default=datetime.utcnow)

    patient = db.relationship('Patient', backref=db.backref('examinations', lazy=True))
    category = db.relationship('Category', backref=db.backref('examinations', lazy=True))

# ======= Рути =======

@app.route('/')
def index():
    patients = Patient.query.all()
    categories = Category.query.all()
    examinations = Examination.query.all()
    return render_template('index.html', patients=patients, categories=categories, examinations=examinations)

@app.route('/add_patient', methods=['POST'])
def add_patient():
    last_name = request.form['last_name']
    first_name = request.form['first_name']
    middle_name = request.form['middle_name']
    birth_date = request.form['birth_date']
    address = request.form['address']
    patient = Patient(last_name=last_name, first_name=first_name, middle_name=middle_name,
                      birth_date=datetime.strptime(birth_date, "%Y-%m-%d"), address=address)
    db.session.add(patient)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/add_category', methods=['POST'])
def add_category():
    name = request.form['name']
    category = Category(category_name=name)
    db.session.add(category)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/add_examination', methods=['POST'])
def add_examination():
    patient_id = request.form['patient_id']
    category_id = request.form['category_id']
    diagnosis = request.form['diagnosis']
    status = request.form['status']
    exam = Examination(patient_id=patient_id, category_id=category_id, diagnosis=diagnosis, status=status)
    db.session.add(exam)
    db.session.commit()
    return redirect(url_for('index'))

# ======= Звіти =======

@app.route('/report')
def report():
    examinations = Examination.query.all()
    return render_template('report.html', examinations=examinations)

@app.route('/stats')
def stats():
    categories = db.session.query(
        Category.category_name,
        db.func.count(Examination.exam_id)
    ).join(Examination).group_by(Category.category_name).all()

    from datetime import datetime
    current_month = datetime.now().month
    current_year = datetime.now().year
    monthly_count = Examination.query.filter(
        db.extract('month', Examination.exam_date) == current_month,
        db.extract('year', Examination.exam_date) == current_year
    ).count()

    recovered_count = Examination.query.filter_by(status="Вилікуваний").count()

    return render_template(
        'stats.html',
        categories=categories,
        monthly_count=monthly_count,
        recovered_count=recovered_count
    )
  

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)