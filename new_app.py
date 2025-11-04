from flask import Flask, render_template, request
import os
from keras.models import load_model
from keras.preprocessing import image
import numpy as np
from werkzeug.utils import secure_filename
import sqlite3

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Load models
model1 = load_model('model/class1_model.h5')
model2 = load_model('model/class2_model.h5')
model3 = load_model('model/class3_model.h5')
model4 = load_model('model/class4_model.h5')
model5 = load_model('model/class5_model.h5')
model6 = load_model('model/class6_model.h5')

database="5.db"

def createtable():
    conn=sqlite3.connect(database)
    cursor=conn.cursor()
    cursor.execute("create table if not exists register(id integer primary key autoincrement, name text,email text,password text)")
    conn.commit()
    conn.close()
createtable()


@app.route('/register', methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form['name']
        email=request.form['email']

        password=request.form['password']
        conn=sqlite3.connect(database)
        cursor=conn.cursor()
        cursor.execute(" SELECT email FROM register WHERE email=?",(email,))
        registered=cursor.fetchall()
        if registered:
            return render_template('register.html', show_alert1=True)
        else:
            cursor.execute("insert into register(name,email,password) values(?,?,?)",(name,email,password))
            conn.commit()
            return render_template('login.html', show_alert2=True)
    return render_template('register.html')



@app.route('/login', methods=["GET", "POST"])
def login():
    global data
    global email
    if request.method == "POST":        
        email = request.form['email']
        password = request.form['password']
        conn = sqlite3.connect(database)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM register WHERE email=? AND password=?", (email, password))
        data = cursor.fetchone()


       

        if data is None:
            return render_template('register.html', show_alert3=True)
        else:
            return render_template('index.html')

    return render_template('login.html')




def predict_damage(image_path):
    # Load and preprocess image (Updated size to match training)
    test_image = image.load_img(image_path, target_size=(224, 224))  
    test_image = image.img_to_array(test_image)
    test_image = np.expand_dims(test_image, axis=0)  # Expand dimensions for batch input
    test_image = test_image / 255.0  # Normalize image (same as training)

    # Get predictions from models
    result1 = model1.predict(test_image)
    result2 = model2.predict(test_image)
    result3 = model3.predict(test_image)

    if np.argmax(result1) == 0:  # Assuming classification model with softmax output
        if np.argmax(result2) == 1:
            if np.argmax(result3) == 1:
                location = 'Rear Damage'
            else:
                location = 'Side Damage'
        else:
            location = 'Front Damage'
    else:
        location = 'Whole Car'

    result4 = model4.predict(test_image)
    result5 = model5.predict(test_image)
    result6 = model6.predict(test_image)

    if np.argmax(result1) == 0:
        if np.argmax(result4) == 1:
            if np.argmax(result5) == 1:
                if np.argmax(result6) == 1:
                    damage_percentage = '75% Damage'
                else:
                    damage_percentage = '50% Damage'
            else:
                damage_percentage = '25% Damage'
        else:
            damage_percentage = 'Below 25% Damage'
    else:
        damage_percentage = 'No Damage'

    # Define cost estimates
    cost_estimates = {
        'Below 25% Damage': "2000 to 5000",
        '25% Damage': "8000 to 15,000",
        '50% Damage': "20,000 to 45,000",
        '75% Damage': "85,000 to 1,50,000",
        'No Damage': "No Need"
    }

    estimated_cost = cost_estimates.get(damage_percentage, "No Need")

    return location, damage_percentage, estimated_cost


@app.route('/')
def index():
    return render_template('register.html')

@app.route('/back')
def back():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return "No file uploaded", 400

    file = request.files['file']
    if file.filename == '':
        return "No selected file", 400

    if file:
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        location, damage_percentage, estimated_cost = predict_damage(file_path)

        return render_template('result.html', image_path=file_path, location=location, damage_percentage=damage_percentage, estimated_cost=estimated_cost)

if __name__ == '__main__':
    app.run(debug=False)
