
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import date

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    code = db.Column(db.String(50))
    professor = db.Column(db.String(100))
    total_classes = db.Column(db.Integer, default=0)
    attended_classes = db.Column(db.Integer, default=0)

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer)
    title = db.Column(db.String(100))
    due_date = db.Column(db.String(20))
    status = db.Column(db.String(20), default="Pending")

@app.route("/subjects", methods=["POST"])
def add_subject():
    data = request.json
    subject = Subject(
        name=data["name"],
        code=data["code"],
        professor=data["professor"]
    )
    db.session.add(subject)
    db.session.commit()
    return jsonify({"message": "Subject added successfully"})

@app.route("/subjects", methods=["GET"])
def get_subjects():
    subjects = Subject.query.all()
    result = []
    for s in subjects:
        attendance = (s.attended_classes / s.total_classes * 100) if s.total_classes > 0 else 0
        result.append({
            "name": s.name,
            "code": s.code,
            "professor": s.professor,
            "attendance": attendance,
            "alert": attendance < 75
        })
    return jsonify(result)

@app.route("/attendance/<int:id>", methods=["POST"])
def update_attendance(id):
    data = request.json
    subject = Subject.query.get(id)
    subject.total_classes += data["total"]
    subject.attended_classes += data["attended"]
    db.session.commit()
    return jsonify({"message": "Attendance updated"})

@app.route("/assignments", methods=["POST"])
def add_assignment():
    data = request.json
    assignment = Assignment(
        subject_id=data["subject_id"],
        title=data["title"],
        due_date=data["due_date"]
    )
    db.session.add(assignment)
    db.session.commit()
    return jsonify({"message": "Assignment added"})

@app.route("/dashboard", methods=["GET"])
def dashboard():
    today = date.today().isoformat()
    assignments = Assignment.query.filter(Assignment.due_date >= today).all()
    return jsonify([
        {"title": a.title, "due_date": a.due_date, "status": a.status}
        for a in assignments
    ])

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
