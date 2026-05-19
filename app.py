# app.py
import os
import pandas as pd
import random
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import mysql.connector
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
import math
from flask_mail import Mail, Message
import pandas as pd
import plotly.express as px
import plotly.io as pio

# ------------------ Flask-Mail Configuration ------------------
app = Flask(__name__)

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'cakilesh65@gmail.com'
app.config['MAIL_PASSWORD'] = 'ompn xqih vfoo pnct'
app.config['MAIL_DEFAULT_SENDER'] = 'abcd@gmail.com'

mail = Mail(app)

app.secret_key = "supersecretkey"

# ------------------ MySQL Connection ------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="agricultural_db",
    charset="utf8",
    autocommit=True
)
cursor = conn.cursor(dictionary=True)

def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="agricultural_db",
        charset="utf8"
    )
    return conn

@app.route('/')
def index():
    return render_template('index.html')
# ------------------ Helper Functions ------------------

def send_email(to_email, username, password):
    """
    Sends login credentials to the newly added user using Flask-Mail
    """
    try:
        subject = "Agriculture Dashboard Access Credentials"
        body = f"""
Hello,

Your login credentials for the Agriculture Dashboard are:

Username: {username}
Password: {password}

Please keep this information secure.

Thank you.
"""
        msg = Message(subject=subject, recipients=[to_email], body=body)
        mail.send(msg)
        print(f"Credentials sent to {to_email}")
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")

# ------------------ Admin Routes ------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        if username == "admin" and password == "admin":
            session['admin_logged_in'] = True
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid credentials!")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))
    return render_template("admin_dashboard.html")

def clean_value(val):
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return None
    return val

@app.route("/admin/upload_dataset", methods=["GET", "POST"])
def upload_dataset():
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        file = request.files.get('file')
        dataset_type = request.form.get('dataset_type')

        if not file:
            flash("No file selected!")
            return redirect(request.url)

        try:
            df = pd.read_csv(file)
            df = df.where(pd.notnull(df), None)
        except Exception as e:
            flash(f"Error reading CSV: {e}")
            return redirect(request.url)

        try:
            if dataset_type == 'crop_data':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO crop_data
                        (year, state, crop, season, area_cultivated, production, soil_type, record_date, price, disaster_type, loss, scheme_name, beneficiaries)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('Year')),
                        clean_value(row.get('State')),
                        clean_value(row.get('Crop')),
                        clean_value(row.get('Season')),
                        clean_value(row.get('Area_Cultivated')),
                        clean_value(row.get('Production')),
                        clean_value(row.get('Soil_Type')),
                        clean_value(row.get('Date')),
                        clean_value(row.get('Price')),
                        clean_value(row.get('Disaster_Type')),
                        clean_value(row.get('Loss')),
                        clean_value(row.get('Scheme_Name')),
                        clean_value(row.get('Beneficiaries'))
                    ))

            elif dataset_type == 'market_prices':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO market_analysis (crop, state, price, demand_trend, best_selling_time, nearby_mandi)
                        VALUES (%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('crop')),
                        clean_value(row.get('state')),
                        clean_value(row.get('price')),
                        clean_value(row.get('demand_trend')),
                        clean_value(row.get('best_selling_time')),
                        clean_value(row.get('nearby_mandi'))
                    ))

            elif dataset_type == 'seed_info':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO seed_info (variety, crop_supported, state, quality_grade, supplier_details, price_range, stock_status, sowing_season)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('variety')),
                        clean_value(row.get('crop_supported')),
                        clean_value(row.get('state')),
                        clean_value(row.get('quality_grade')),
                        clean_value(row.get('supplier_details')),
                        clean_value(row.get('price_range')),
                        clean_value(row.get('stock_status')),
                        clean_value(row.get('sowing_season'))
                    ))

            elif dataset_type == 'fertilizer_info':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO fertilizer_info (fertilizer_type, suitable_crops, dosage_method, seasonal_usage, safety_precautions, subsidy_details)
                        VALUES (%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('fertilizer_type')),
                        clean_value(row.get('suitable_crops')),
                        clean_value(row.get('dosage_method')),
                        clean_value(row.get('seasonal_usage')),
                        clean_value(row.get('safety_precautions')),
                        clean_value(row.get('subsidy_details'))
                    ))

            elif dataset_type == 'pesticide_info':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO pesticide_info (target_pest_disease, chemical_option, organic_option, dosage, safety_guidelines, waiting_period)
                        VALUES (%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('target_pest_disease')),
                        clean_value(row.get('chemical_option')),
                        clean_value(row.get('organic_option')),
                        clean_value(row.get('dosage')),
                        clean_value(row.get('safety_guidelines')),
                        clean_value(row.get('waiting_period'))
                    ))

            elif dataset_type == 'machinery_info':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO machinery_info
                        (machinery_type, usage_info, cost, rental_availability, fuel_consumption, maintenance_tips, subsidy_eligibility, dealer_info)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('machinery_type')),
                        clean_value(row.get('usage_info')),
                        clean_value(row.get('cost')),
                        clean_value(row.get('rental_availability')),
                        clean_value(row.get('fuel_consumption')),
                        clean_value(row.get('maintenance_tips')),
                        clean_value(row.get('subsidy_eligibility')),
                        clean_value(row.get('dealer_info'))
                    ))

            elif dataset_type == 'govt_schemes':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO govt_schemes (scheme_name, benefits, eligibility_criteria, application_process, required_documents, deadlines, insurance_schemes, loan_subsidy)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('scheme_name')),
                        clean_value(row.get('benefits')),
                        clean_value(row.get('eligibility_criteria')),
                        clean_value(row.get('application_process')),
                        clean_value(row.get('required_documents')),
                        clean_value(row.get('deadlines')),
                        clean_value(row.get('insurance_schemes')),
                        clean_value(row.get('loan_subsidy'))
                    ))

            elif dataset_type == 'chatbot_data':
                for _, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO chatbot_data (intent, user_query, bot_response, language)
                        VALUES (%s,%s,%s,%s)
                    """, (
                        clean_value(row.get('intent')),
                        clean_value(row.get('user_query')),
                        clean_value(row.get('bot_response')),
                        clean_value(row.get('language'))
                    ))

            else:
                flash("Invalid dataset type selected!")
                return redirect(request.url)

            conn.commit()
            flash(f"{dataset_type.replace('_',' ').title()} uploaded successfully!")

        except mysql.connector.Error as e:
            conn.rollback()
            flash(f"MySQL Error: {e}")

    return render_template("upload_dataset.html")



@app.route("/admin/add_user", methods=["GET","POST"])
def add_user():
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        # Get form data
        user_type = request.form.get('user_type')  # researcher | expert | gov
        name = request.form.get('name')
        email = request.form.get('email')
        mobile = request.form.get('mobile')
        username = request.form.get('username')
        password = request.form.get('password')

        try:
            # Insert into respective table
            if user_type == 'expert':
                cursor.execute("""
                    INSERT INTO expert (name,email,mobile,username,password)
                    VALUES (%s,%s,%s,%s,%s)
                """, (name, email, mobile, username, password))

            elif user_type == 'gov':
                cursor.execute("""
                    INSERT INTO government_official (name,email,mobile,username,password)
                    VALUES (%s,%s,%s,%s,%s)
                """, (name, email, mobile, username, password))

            else:
                flash("Invalid user type!")
                return redirect(request.url)

            conn.commit()

            # Send email with credentials
            try:
                subject = "Agriculture Dashboard Access Credentials"
                body = f"""
Hello {name},

Your login credentials for the Agriculture Dashboard are:

Username: {username}
Password: {password}

Please keep this information secure.

Thank you.
"""
                msg = Message(subject=subject, recipients=[email], body=body)
                mail.send(msg)
                flash(f"{user_type.capitalize()} added successfully and credentials sent to {email}!")
            except Exception as e:
                flash(f"{user_type.capitalize()} added, but failed to send email: {e}")

        except Exception as e:
            conn.rollback()
            flash(f"Failed to add user: {e}")

    return render_template("add_user.html")

# ------------------ Admin: Manage Users ------------------

@app.route("/admin/view_users", methods=["GET","POST"])
def admin_view_users():
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))

    # Fetch all users
    cursor.execute("SELECT id, name, email, mobile, username, 'farmer' AS user_type FROM farmer")
    farmers = cursor.fetchall()

    cursor.execute("SELECT id, name, email, mobile, username, 'expert' AS user_type FROM expert")
    experts = cursor.fetchall()

    cursor.execute("SELECT id, name, email, mobile, username, 'govt_official' AS user_type FROM government_official")
    govs = cursor.fetchall()

    all_users = farmers + experts + govs
    return render_template("view_users.html", users=all_users)


from flask import request, redirect, url_for, flash, render_template
def get_user(user_type, user_id):
    table_name = ""
    if user_type == "government_official":
        table_name = "government_official"
    elif user_type == "expert":
        table_name = "expert"
    elif user_type == "farmer":
        table_name = "farmer"

    cursor.execute(f"SELECT * FROM {table_name} WHERE id = %s", (user_id,))
    return cursor.fetchone()

def update_user(user_type, user_id, name, email, mobile, username):
    table_name = ""
    if user_type == "government_official":
        table_name = "government_official"
    elif user_type == "expert":
        table_name = "expert"
    elif user_type == "farmer":
        table_name = "farmer"

    cursor.execute(f"""
        UPDATE {table_name} 
        SET name=%s, email=%s, mobile=%s, username=%s 
        WHERE id=%s
    """, (name, email, mobile, username, user_id))
    conn.commit()

@app.route("/admin/edit_user/<user_type>/<int:user_id>", methods=["GET", "POST"])
def admin_edit_user(user_type, user_id):
    user = get_user(user_type, user_id)
    if not user:
        flash("User not found", "danger")
        return redirect(url_for("admin_view_users"))

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        mobile = request.form.get("mobile")
        username = request.form.get("username")

        update_user(user_type, user_id, name, email, mobile, username)
        flash("User updated successfully!", "success")
        return redirect(url_for("admin_view_users"))

    return render_template("edit_user.html", user=user, user_type=user_type)


@app.route("/admin/delete_user/<user_type>/<int:user_id>")
def admin_delete_user(user_type, user_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))

    table_map = {
        'farmer': 'farmer',
        'expert': 'expert',
        'gov': 'government_official'
    }

    if user_type not in table_map:
        flash("Invalid user type!")
        return redirect(url_for("admin_view_users"))

    table = table_map[user_type]
    cursor.execute(f"DELETE FROM {table} WHERE id=%s", (user_id,))
    conn.commit()
    flash(f"{user_type.capitalize()} deleted successfully!")
    return redirect(url_for("admin_view_users"))


# ------------------ Farmer Routes ------------------

@app.route("/farmer/register", methods=["GET","POST"])
def farmer_register():
    if request.method == "POST":
        name = request.form['name']
        email = request.form['email']
        mobile = request.form['mobile']
        location = request.form['location']
        username = request.form['username']
        password = request.form['password']
        cursor.execute("INSERT INTO farmer (name,email,mobile,location,username,password) VALUES (%s,%s,%s,%s,%s,%s)",
                       (name,email,mobile,location,username,password))
        conn.commit()
        flash("Registration successful!")
        return redirect(url_for("farmer_login"))
    return render_template("farmer_register.html")

@app.route("/farmer/login", methods=["GET", "POST"])
@app.route("/farmer/login/", methods=["GET", "POST"])
def farmer_login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM farmer WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()

        if user:
            session['farmer_logged_in'] = True
            session['farmer_id'] = user['id']
            return redirect(url_for("farmer_dashboard"))
        else:
            flash("Invalid credentials!")

    return render_template("farmer_login.html")

import pandas as pd
from flask import jsonify

@app.route("/api/dashboard-data")
def dashboard_data():

    # ===== LOAD CSV =====
    crop_df = pd.read_csv("dataset/crop_data.csv")
    fert_df = pd.read_csv("dataset/fertilizer_info.csv")
    pest_df = pd.read_csv("dataset/pesticide_info.csv")
    seed_df = pd.read_csv("dataset/seed_info.csv")

    # ===== CLEAN =====
    crop_df["Production"] = pd.to_numeric(crop_df["Production"], errors='coerce')
    crop_df["Loss"] = pd.to_numeric(crop_df["Loss"], errors='coerce')

    crop_df.fillna(0, inplace=True)

    # ===== CHART DATA =====

    # 1 State
    state = crop_df.groupby("State")["Production"].sum().reset_index()

    # 2 Crop
    crop = crop_df.groupby("Crop")["Production"].sum().reset_index()

    # 3 Year
    year = crop_df.groupby("Year")["Production"].sum().reset_index()

    # 4 Disaster
    disaster = crop_df.groupby("Disaster_Type")["Loss"].sum().reset_index()

    # 5 Season
    season = crop_df.groupby("Season")["Production"].sum().reset_index()

    # 6 Soil
    soil = crop_df.groupby("Soil_Type")["Production"].sum().reset_index()

    # 7 Price avg
    price = crop_df.groupby("Crop")["Price"].mean().reset_index()

    # 8 Area vs Production
    area = crop_df.groupby("State")[["Area_Cultivated","Production"]].sum().reset_index()

    # 9 Top 5 states
    top_states = state.sort_values(by="Production", ascending=False).head(5)

    # 10 Beneficiaries
    scheme = crop_df.groupby("Scheme_Name")["Beneficiaries"].sum().reset_index()

    # ===== FERTILIZER =====
    fert = fert_df.groupby("fertilizer_type").size().reset_index(name="count")

    # ===== PESTICIDE =====
    pest = pest_df.groupby("chemical_option").size().reset_index(name="count")

    # ===== SEEDS =====
    seed_stock = seed_df.groupby("stock_status").size().reset_index(name="count")

    seed_crop = seed_df.groupby("crop_supported").size().reset_index(name="count")

    return jsonify({
        "state": state.to_dict(orient="records"),
        "crop": crop.to_dict(orient="records"),
        "year": year.to_dict(orient="records"),
        "disaster": disaster.to_dict(orient="records"),
        "season": season.to_dict(orient="records"),
        "soil": soil.to_dict(orient="records"),
        "price": price.to_dict(orient="records"),
        "area": area.to_dict(orient="records"),
        "top_states": top_states.to_dict(orient="records"),
        "scheme": scheme.to_dict(orient="records"),
        "fert": fert.to_dict(orient="records"),
        "pest": pest.to_dict(orient="records"),
        "seed_stock": seed_stock.to_dict(orient="records"),
        "seed_crop": seed_crop.to_dict(orient="records")
    })

@app.route("/farmer/dashboard", methods=["GET"])
def farmer_dashboard():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    return render_template("farmer_dashboard.html")
# ------------------ Farmer: Metabase Dashboards ------------------

@app.route("/farmer/fertilizer-dashboard")
def farmer_fertilizer_dashboard():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    metabase_embed_url = (
        "http://localhost:3000/public/dashboard/cf230514-b24f-433c-b083-082d6b600266"
    )

    return render_template(
        "farmer_metabase.html",
        title="Fertilizer Information",
        metabase_embed_url=metabase_embed_url
    )


@app.route("/farmer/pesticide-dashboard")
def farmer_pesticide_dashboard():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    metabase_embed_url = (
        "http://localhost:3000/public/dashboard/41e2759f-0da8-47ab-a99d-a0e530ed5b6c"
    )

    return render_template(
        "farmer_metabase.html",
        title="Pesticide Information",
        metabase_embed_url=metabase_embed_url
    )


@app.route("/farmer/seed-dashboard")
def farmer_seed_dashboard():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    metabase_embed_url = (
        "http://localhost:3000/public/dashboard/2056cc2e-3e2e-40ce-b52e-67cb154877da"
    )

    return render_template(
        "farmer_metabase.html",
        title="Seed Information",
        metabase_embed_url=metabase_embed_url
    )


@app.route("/farmer/market-dashboard")
def farmer_market_dashboard():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    metabase_embed_url = (
        "http://localhost:3000/public/dashboard/902d203c-3c3a-4ee8-9cca-64a9aa0b8d67"
    )

    return render_template(
        "farmer_metabase.html",
        title="Market Analysis",
        metabase_embed_url=metabase_embed_url
    )


@app.route("/farmer/chatbot", methods=["GET","POST"])
def farmer_chatbot():
    if request.method == "POST":
        message = request.form['message']
        cursor.execute("SELECT bot_response FROM chatbot_data WHERE user_query LIKE %s LIMIT 1", ('%'+message+'%',))
        res = cursor.fetchone()
        reply = res['bot_response'] if res else "Sorry, I didn't understand."
        return jsonify({'reply': reply})
    return render_template("farmer_chatbot.html")

@app.route("/farmer/forum", methods=["GET", "POST"])
def farmer_forum():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    if request.method == "POST":
        post_content = request.form['post_content']
        cursor.execute("""
            INSERT INTO forum_posts (user_type, user_id, post_content) 
            VALUES (%s, %s, %s)
        """, ('farmer', session['farmer_id'], post_content))
        conn.commit()
        flash("Post submitted!")

    # Fetch posts including expert replies
    cursor.execute("""
        SELECT f.post_content, f.expert_reply, fr.name 
        FROM forum_posts f
        LEFT JOIN farmer fr ON f.user_id = fr.id
        WHERE f.user_type='farmer'
        ORDER BY f.created_at DESC
    """)
    posts = cursor.fetchall()
    return render_template("farmer_forum.html", posts=posts)

# ------------------ Farmer: Add/Update Agricultural Info ------------------
@app.route("/farmer/agri_info", methods=["GET", "POST"])
def farmer_agri_info():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    farmer_id = session['farmer_id']

    # Fetch existing data
    cursor.execute("SELECT * FROM farmer_seed WHERE farmer_id=%s", (farmer_id,))
    seed = cursor.fetchone()

    cursor.execute("SELECT * FROM farmer_fertilizer WHERE farmer_id=%s", (farmer_id,))
    fertilizer = cursor.fetchone()

    cursor.execute("SELECT * FROM farmer_pesticide WHERE farmer_id=%s", (farmer_id,))
    pesticide = cursor.fetchone()

    cursor.execute("SELECT * FROM farmer_machinery WHERE farmer_id=%s", (farmer_id,))
    machinery = cursor.fetchone()

    if request.method == "POST":
        info_type = request.form.get("info_type")

        # ------------------ Seed ------------------
        if info_type == "seed":
            if seed:  # update
                cursor.execute("""
                    UPDATE farmer_seed SET
                        variety=%s, crop_supported=%s, state=%s, quality_grade=%s,
                        supplier_details=%s, price_range=%s, stock_status=%s, sowing_season=%s
                    WHERE farmer_id=%s
                """, (
                    request.form['seed_variety'],
                    request.form['seed_crop_supported'],
                    request.form['seed_state'],
                    request.form['seed_quality_grade'],
                    request.form['seed_supplier_details'],
                    request.form['seed_price_range'],
                    request.form['seed_stock_status'],
                    request.form['seed_sowing_season'],
                    farmer_id
                ))
            else:  # insert
                cursor.execute("""
                    INSERT INTO farmer_seed (farmer_id,variety,crop_supported,state,quality_grade,
                                             supplier_details,price_range,stock_status,sowing_season)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (
                    farmer_id,
                    request.form['seed_variety'],
                    request.form['seed_crop_supported'],
                    request.form['seed_state'],
                    request.form['seed_quality_grade'],
                    request.form['seed_supplier_details'],
                    request.form['seed_price_range'],
                    request.form['seed_stock_status'],
                    request.form['seed_sowing_season']
                ))
            flash("Seed information saved!")

        # ------------------ Fertilizer ------------------
        if info_type == "fertilizer":
            if fertilizer:
                cursor.execute("""
                    UPDATE farmer_fertilizer SET
                        fertilizer_type=%s, suitable_crops=%s, dosage_method=%s,
                        seasonal_usage=%s, safety_precautions=%s, subsidy_details=%s
                    WHERE farmer_id=%s
                """, (
                    request.form.get('fertilizer_type'),
                    request.form.get('fertilizer_suitable_crops'),
                    request.form.get('fertilizer_dosage_method'),
                    request.form.get('fertilizer_seasonal_usage'),
                    request.form.get('fertilizer_safety_precautions'),
                    request.form.get('fertilizer_subsidy_details'),
                    farmer_id
                ))
            else:
                cursor.execute("""
                    INSERT INTO farmer_fertilizer
                    (farmer_id,fertilizer_type,suitable_crops,dosage_method,seasonal_usage,safety_precautions,subsidy_details)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)
                """, (
                    farmer_id,
                    request.form.get('fertilizer_type'),
                    request.form.get('fertilizer_suitable_crops'),
                    request.form.get('fertilizer_dosage_method'),
                    request.form.get('fertilizer_seasonal_usage'),
                    request.form.get('fertilizer_safety_precautions'),
                    request.form.get('fertilizer_subsidy_details')
                ))
            flash("Fertilizer information saved!")

        # ------------------ Pesticide ------------------
        elif info_type == "pesticide":
            if pesticide:
                cursor.execute("""
                    UPDATE farmer_pesticide SET
                        target_pest_disease=%s, chemical_option=%s, organic_option=%s,
                        dosage=%s, safety_guidelines=%s, waiting_period=%s
                    WHERE farmer_id=%s
                """, (
                    request.form.get('pest_target'),
                    request.form.get('pest_chemical_option'),
                    request.form.get('pest_organic_option'),
                    request.form.get('pest_dosage'),
                    request.form.get('pest_safety_guidelines'),
                    request.form.get('pest_waiting_period'),
                    farmer_id
                ))
            else:
                cursor.execute("""
                    INSERT INTO farmer_pesticide
                    (farmer_id,target_pest_disease,chemical_option,organic_option,dosage,safety_guidelines,waiting_period)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)
                """, (
                    farmer_id,
                    request.form.get('pest_target'),
                    request.form.get('pest_chemical_option'),
                    request.form.get('pest_organic_option'),
                    request.form.get('pest_dosage'),
                    request.form.get('pest_safety_guidelines'),
                    request.form.get('pest_waiting_period')
                ))
            flash("Pesticide information saved!")

        # ------------------ Machinery ------------------
        elif info_type == "machinery":
            if machinery:
                cursor.execute("""
                    UPDATE farmer_machinery SET
                        machinery_type=%s, usage_info=%s, cost=%s, rental_availability=%s,
                        fuel_consumption=%s, maintenance_tips=%s, subsidy_eligibility=%s, dealer_info=%s
                    WHERE farmer_id=%s
                """, (
                    request.form.get('machinery_type'),
                    request.form.get('machinery_usage_info'),
                    request.form.get('machinery_cost'),
                    request.form.get('machinery_rental'),
                    request.form.get('machinery_fuel'),
                    request.form.get('machinery_maintenance'),
                    request.form.get('machinery_subsidy'),
                    request.form.get('machinery_dealer'),
                    farmer_id
                ))
            else:
                cursor.execute("""
                    INSERT INTO farmer_machinery
                    (farmer_id,machinery_type,usage_info,cost,rental_availability,fuel_consumption,
                     maintenance_tips,subsidy_eligibility,dealer_info)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (
                    farmer_id,
                    request.form.get('machinery_type'),
                    request.form.get('machinery_usage_info'),
                    request.form.get('machinery_cost'),
                    request.form.get('machinery_rental'),
                    request.form.get('machinery_fuel'),
                    request.form.get('machinery_maintenance'),
                    request.form.get('machinery_subsidy'),
                    request.form.get('machinery_dealer')
                ))
            flash("Machinery information saved!")


        conn.commit()
        return redirect(url_for("farmer_agri_info"))

    return render_template("farmer_agri_info.html",
                           seed=seed, fertilizer=fertilizer,
                           pesticide=pesticide, machinery=machinery)

# ------------------ Farmer: Insurance ------------------
@app.route("/farmer/insurance", methods=["GET", "POST"])
def farmer_insurance():
    if not session.get('farmer_logged_in'):
        return redirect(url_for("farmer_login"))

    # Fetch all available plans
    cursor.execute("SELECT * FROM insurance_plans ORDER BY created_at DESC")
    plans = cursor.fetchall()

    if request.method == "POST":
        plan_id = request.form.get('plan_id')
        message = request.form.get('farmer_message')

        # Insert farmer application
        cursor.execute("""
            INSERT INTO farmer_insurance_applications
            (farmer_id, plan_id, farmer_message)
            VALUES (%s,%s,%s)
        """, (session['farmer_id'], plan_id, message))
        conn.commit()
        flash("Insurance application submitted successfully!")

    # Fetch farmer's applications
    cursor.execute("""
        SELECT a.*, p.plan_name 
        FROM farmer_insurance_applications a
        LEFT JOIN insurance_plans p ON a.plan_id = p.id
        WHERE a.farmer_id=%s
        ORDER BY a.applied_at DESC
    """, (session['farmer_id'],))
    applications = cursor.fetchall()

    return render_template("farmer_insurance.html", plans=plans, applications=applications)

# ------------------ Government: Manage Insurance ------------------
@app.route("/gov/insurance", methods=["GET", "POST"])
def gov_insurance():
    if not session.get('gov_logged_in'):
        return redirect(url_for("gov_login"))

    # Govt can add new insurance plans
    if request.method == "POST" and 'plan_name' in request.form:
        plan_name = request.form['plan_name']
        premium = request.form['premium_estimation']
        process = request.form['claim_process']
        cursor.execute("""
            INSERT INTO insurance_plans (plan_name, premium_estimation, claim_process)
            VALUES (%s,%s,%s)
        """, (plan_name, premium, process))
        conn.commit()
        flash("Insurance plan added successfully!")

    # Fetch all plans
    cursor.execute("SELECT * FROM insurance_plans ORDER BY created_at DESC")
    plans = cursor.fetchall()

    # Fetch all farmer applications
    cursor.execute("""
        SELECT a.*, f.name AS farmer_name, p.plan_name
        FROM farmer_insurance_applications a
        LEFT JOIN farmer f ON a.farmer_id = f.id
        LEFT JOIN insurance_plans p ON a.plan_id = p.id
        ORDER BY a.applied_at DESC
    """)
    applications = cursor.fetchall()

    return render_template("gov_insurance.html", plans=plans, applications=applications)

# ------------------ Govt: Approve/Reject Application ------------------
@app.route("/gov/insurance_action/<int:app_id>/<action>", methods=["POST"])
def gov_insurance_action(app_id, action):
    if not session.get('gov_logged_in'):
        return redirect(url_for("gov_login"))
    if action not in ['Approved','Rejected']:
        flash("Invalid action!")
        return redirect(url_for("gov_insurance"))

    govt_msg = request.form.get('gov_message', '')
    cursor.execute("""
        UPDATE farmer_insurance_applications
        SET status=%s, govt_message=%s
        WHERE id=%s
    """, (action, govt_msg, app_id))
    conn.commit()
    flash(f"Application {action.lower()} successfully!")
    return redirect(url_for("gov_insurance"))

# ------------------ Expert Routes ------------------

@app.route("/expert/login", methods=["GET","POST"])
def expert_login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        cursor.execute("SELECT * FROM expert WHERE username=%s AND password=%s",(username,password))
        user = cursor.fetchone()
        if user:
            session['expert_logged_in'] = True
            session['expert_id'] = user['id']
            return redirect(url_for("expert_dashboard"))
        else:
            flash("Invalid credentials!")
    return render_template("expert_login.html")

@app.route("/expert/dashboard", methods=["GET", "POST"])
def expert_dashboard():
    if not session.get('expert_logged_in'):
        return redirect(url_for("expert_login"))

    if request.method == "POST":
        query_id = request.form['query_id']
        response = request.form['response']
        cursor.execute("""
            UPDATE forum_posts 
            SET expert_reply = %s
            WHERE id = %s
        """, (response, query_id))
        conn.commit()
        flash("Response submitted!")

    # Fetch all farmer posts
    cursor.execute("""
        SELECT f.id, f.post_content, f.expert_reply, fr.name 
        FROM forum_posts f
        LEFT JOIN farmer fr ON f.user_id = fr.id
        WHERE f.user_type='farmer'
        ORDER BY f.created_at DESC
    """)
    queries = cursor.fetchall()
    return render_template("expert_dashboard.html", queries=queries)



# ------------------ Government Official Routes ------------------

@app.route("/gov/login", methods=["GET", "POST"])
def gov_login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM government_official WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()

        if user:
            session['gov_logged_in'] = True
            session['gov_id'] = user['id']
            return redirect(url_for("gov_crop_analysis"))
        else:
            flash("Invalid credentials!")

    return render_template("gov_login.html")



@app.route("/gov/crop-analysis")
def gov_crop_analysis():
    if not session.get('gov_logged_in'):
        return redirect(url_for("gov_login"))

    cursor.execute("""
        SELECT state, crop, SUM(production) AS total_production
        FROM crop_data
        GROUP BY state, crop
    """)
    data = cursor.fetchall()

    return render_template("gov_crop_analysis.html", data=data)

@app.route("/gov/scheme-impact")
def gov_scheme_impact():
    if not session.get('gov_logged_in'):
        return redirect(url_for("gov_login"))

    cursor.execute("""
        SELECT scheme_name, SUM(beneficiaries) AS total_beneficiaries
        FROM crop_data
        WHERE scheme_name IS NOT NULL
        GROUP BY scheme_name
    """)
    schemes = cursor.fetchall()

    return render_template("gov_scheme_impact.html", schemes=schemes)

@app.route("/gov/food-security")
def gov_food_security():
    if not session.get('gov_logged_in'):
        return redirect(url_for("gov_login"))

    cursor.execute("""
        SELECT year, SUM(production) AS total_production
        FROM crop_data
        GROUP BY year
        ORDER BY year
    """)
    food_data = cursor.fetchall()

    return render_template("gov_food_security.html", food_data=food_data)

@app.route("/gov/sustainability")
def gov_sustainability():
    if not session.get('gov_logged_in'):
        return redirect(url_for("gov_login"))

    cursor.execute("""
        SELECT soil_type, COUNT(*) AS usage_count
        FROM crop_data
        GROUP BY soil_type
    """)
    sustainability = cursor.fetchall()

    return render_template(
        "gov_sustainability.html",
        sustainability=sustainability
    )


@app.route("/analysis/climate")
def climate_analysis():
    cursor.execute("""
        SELECT
            state,
            ROUND(AVG(rainfall_mm),1) AS avg_rainfall,
            ROUND(AVG(avg_temperature),1) AS avg_temp,
            ROUND(AVG(yield_per_hectare),2) AS avg_yield,
            SUM(COALESCE(crop_loss_percent,0)) AS disaster_loss
        FROM agri_analysis_data
        GROUP BY state
        ORDER BY state
    """)
    data = cursor.fetchall()
    return render_template("climate_impact.html", data=data)


@app.route("/analysis/soil")
def soil_analysis():
    cursor.execute("""
        SELECT
            soil_type,
            ROUND(AVG(yield_per_hectare),2) AS avg_yield,
            ROUND(AVG(fertilizer_usage),1) AS avg_fertilizer
        FROM agri_analysis_data
        WHERE soil_type IS NOT NULL
        GROUP BY soil_type
    """)
    data = cursor.fetchall()
    return render_template("soil_impact.html", data=data)


@app.route("/analysis/crop-pattern")
def crop_pattern():
    cursor.execute("""
        SELECT
            crop,
            SUM(area_cultivated) AS total_area,
            SUM(production) AS total_production
        FROM agri_analysis_data
        WHERE crop IS NOT NULL
        GROUP BY crop
    """)
    data = cursor.fetchall()
    return render_template("crop_pattern.html", data=data)


@app.route("/analysis/region")
def region_analysis():
    cursor.execute("""
        SELECT
            region,
            SUM(production) AS total_production,
            ROUND(AVG(growth_rate),2) AS avg_growth
        FROM agri_analysis_data
        WHERE region IS NOT NULL
        GROUP BY region
    """)
    data = cursor.fetchall()
    return render_template("region_analysis.html", data=data)

@app.route("/disaster-impact")
def disaster_impact():

    # 1️⃣ Disaster-wise total crop loss
    cursor.execute("""
        SELECT 
            disaster_type,
            SUM(crop_loss_percent) AS total_loss
        FROM agri_analysis_data
        WHERE disaster_type IS NOT NULL
        GROUP BY disaster_type
        ORDER BY total_loss DESC
    """)
    disaster_loss = cursor.fetchall()

    # 2️⃣ Year-wise affected area
    cursor.execute("""
        SELECT 
            year,
            SUM(affected_area) AS affected_area
        FROM agri_analysis_data
        WHERE affected_area > 0
        GROUP BY year
        ORDER BY year
    """)
    affected_area = cursor.fetchall()

    # 3️⃣ Crop-wise average loss
    cursor.execute("""
        SELECT 
            crop,
            ROUND(AVG(crop_loss_percent),2) AS avg_loss
        FROM agri_analysis_data
        WHERE crop_loss_percent > 0
        GROUP BY crop
        ORDER BY avg_loss DESC
    """)
    crop_loss = cursor.fetchall()

    # 4️⃣ State-wise disaster frequency
    cursor.execute("""
        SELECT 
            state,
            COUNT(*) AS disaster_count
        FROM agri_analysis_data
        WHERE disaster_type IS NOT NULL
        GROUP BY state
        ORDER BY disaster_count DESC
    """)
    state_disasters = cursor.fetchall()

    return render_template(
        "disaster_impact.html",
        disaster_loss=disaster_loss,
        affected_area=affected_area,
        crop_loss=crop_loss,
        state_disasters=state_disasters
    )



@app.route("/analysis/resource-utilization")
def resource_utilization():
    cursor.execute("""
        SELECT state, irrigation_coverage, fertilizer_usage
        FROM agri_analysis_data
    """)
    data = cursor.fetchall()
    return render_template("resource_utilization.html", data=data)



@app.route("/gov/logout")
def gov_logout():
    session.pop('gov_logged_in', None)
    session.pop('gov_id', None)
    return redirect(url_for("gov_login"))

# ------------------ Logout ------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ------------------ Run App ------------------
if __name__ == "__main__":
    app.run(debug=True)
