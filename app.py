from __future__ import annotations

import os
from functools import lru_cache
from io import BytesIO
from typing import Any, Dict, List, Optional

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from ai_edge_litert.interpreter import Interpreter
import mysql.connector
import numpy as np
from PIL import Image, UnidentifiedImageError
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "smart-agri-secret")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

# Fallback dataset used when MySQL is unavailable.
FALLBACK_PLANTS: List[Dict[str, Any]] = [
    {
        "id": 1,
        "name": "Tomato",
        "scientific_name": "Solanum lycopersicum",
        "category": "vegetable",
        "disease": "Early Blight",
        "disease_details": "Fungal disease causing dark concentric leaf spots and lower leaf drop.",
        "growth_duration": "90-110 days",
        "sowing_period": "January-March",
        "harvest_period": "May-July",
        "climate": "Warm and sunny",
        "soil_type": "Loamy soil",
        "fertilizer": "NPK 18:18:18 + compost",
        "image_url": "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=800&q=80",
        "description": "Tomato is a high-value vegetable rich in vitamins and widely used in salads and sauces.",
    },
    {
        "id": 2,
        "name": "Spinach",
        "scientific_name": "Spinacia oleracea",
        "category": "vegetable",
        "disease": "Downy Mildew",
        "disease_details": "Yellow patches on leaves with fluffy fungal growth underneath.",
        "growth_duration": "35-45 days",
        "sowing_period": "October-December",
        "harvest_period": "November-February",
        "climate": "Cool climate",
        "soil_type": "Well-drained soil",
        "fertilizer": "Organic manure and micronutrient mix",
        "image_url": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=800&q=80",
        "description": "Spinach grows fast and is rich in iron, folate, and other nutrients.",
    },
    {
        "id": 3,
        "name": "Carrot",
        "scientific_name": "Daucus carota",
        "category": "vegetable",
        "disease": "Leaf Spot",
        "disease_details": "Brown lesions with yellow halos appearing on leaves.",
        "growth_duration": "70-80 days",
        "sowing_period": "June-August",
        "harvest_period": "September-November",
        "climate": "Cool weather",
        "soil_type": "Sandy loam",
        "fertilizer": "Potassium-rich fertilizer",
        "image_url": "https://images.unsplash.com/photo-1445282768818-728615cc910a?auto=format&fit=crop&w=800&q=80",
        "description": "Carrot is a common root crop known for its high beta-carotene content.",
    },
    {
        "id": 4,
        "name": "Cabbage",
        "scientific_name": "Brassica oleracea",
        "category": "vegetable",
        "disease": "Clubroot",
        "disease_details": "Roots become swollen and plants wilt despite adequate watering.",
        "growth_duration": "80-100 days",
        "sowing_period": "June-September",
        "harvest_period": "October-December",
        "climate": "Cool climate",
        "soil_type": "Moist, fertile soil",
        "fertilizer": "Balanced NPK with lime",
        "image_url": "https://images.unsplash.com/photo-1570586437263-ab629fccc818?auto=format&fit=crop&w=800&q=80",
        "description": "Cabbage is a leafy vegetable with high fibre and nutrition value.",
    },
    {
        "id": 5,
        "name": "Chilli",
        "scientific_name": "Capsicum annuum",
        "category": "vegetable",
        "disease": "Anthracnose",
        "disease_details": "Sunken fruit spots with black lesions and decay.",
        "growth_duration": "100-120 days",
        "sowing_period": "February-April",
        "harvest_period": "June-September",
        "climate": "Warm climate",
        "soil_type": "Loamy soil",
        "fertilizer": "Urea + phosphorus + potash",
        "image_url": "https://images.unsplash.com/photo-1588252303782-cb80119abd6d?auto=format&fit=crop&w=800&q=80",
        "description": "Chilli is valued for its heat and vibrant flavour in many cuisines.",
    },
    {
        "id": 6,
        "name": "Apple",
        "scientific_name": "Malus domestica",
        "category": "fruit",
        "disease": "Apple Scab",
        "disease_details": "Dark olive lesions on leaves and fruit impacting quality.",
        "growth_duration": "150-180 days",
        "sowing_period": "January-February",
        "harvest_period": "September-November",
        "climate": "Temperate climate",
        "soil_type": "Well-drained loam",
        "fertilizer": "Nitrogen and calcium sprays",
        "image_url": "https://images.unsplash.com/photo-1567306226416-28f0efdc88ce?auto=format&fit=crop&w=800&q=80",
        "description": "Apple is a major fruit crop grown in temperate regions for fresh consumption and processing.",
    },
    {
        "id": 7,
        "name": "Mango",
        "scientific_name": "Mangifera indica",
        "category": "fruit",
        "disease": "Powdery Mildew",
        "disease_details": "White powdery coating on leaves, flowers, and young shoots.",
        "growth_duration": "120-150 days",
        "sowing_period": "January-February",
        "harvest_period": "April-July",
        "climate": "Tropical climate",
        "soil_type": "Deep fertile soil",
        "fertilizer": "Organic compost and micronutrients",
        "image_url": "https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=800&q=80",
        "description": "Mango is a tropical fruit with high sugar content and rich aroma.",
    },
    {
        "id": 8,
        "name": "Banana",
        "scientific_name": "Musa paradisiaca",
        "category": "fruit",
        "disease": "Sigatoka",
        "disease_details": "Yellow streaks and dark spots on leaves reducing photosynthesis.",
        "growth_duration": "9-12 months",
        "sowing_period": "Year-round",
        "harvest_period": "Any season",
        "climate": "Humid tropical climate",
        "soil_type": "Rich loamy soil",
        "fertilizer": "Potash and nitrogen fertilizers",
        "image_url": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=800&q=80",
        "description": "Banana is a staple fruit crop valued for its quick growth and high nutritional value.",
    },
    {
        "id": 9,
        "name": "Grapes",
        "scientific_name": "Vitis vinifera",
        "category": "fruit",
        "disease": "Downy Mildew",
        "disease_details": "Cottony white fungal growth spreads rapidly on leaves and bunches.",
        "growth_duration": "90-120 days",
        "sowing_period": "January-February",
        "harvest_period": "March-May",
        "climate": "Warm and dry climate",
        "soil_type": "Loamy and fertile soil",
        "fertilizer": "Balanced NPK with micronutrients",
        "image_url": "https://images.unsplash.com/photo-1515586000433-45406d8e6662?auto=format&fit=crop&w=800&q=80",
        "description": "Grapes are widely grown for fresh fruit, juice, and wine production.",
    },
    {
        "id": 10,
        "name": "Orange",
        "scientific_name": "Citrus sinensis",
        "category": "fruit",
        "disease": "Canker",
        "disease_details": "Oily lesions with raised corky tissue on leaves and fruit.",
        "growth_duration": "180-240 days",
        "sowing_period": "March-May",
        "harvest_period": "October-December",
        "climate": "Subtropical climate",
        "soil_type": "Well-drained sandy loam",
        "fertilizer": "Nitrogen and zinc foliar sprays",
        "image_url": "https://images.unsplash.com/photo-1547514701-42782101795e?auto=format&fit=crop&w=800&q=80",
        "description": "Orange is a citrus fruit that is rich in vitamin C and widely cultivated for fresh fruit markets.",
    },
]

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "mysql123"),
        database=os.getenv("MYSQL_DB", "smart_agriculture_app"),
        connection_timeout=5,
    )


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = %s",
            (email,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def save_user(name: str, email: str, password_hash: str) -> None:
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (name, email, password_hash),
        )
        connection.commit()
    except mysql.connector.Error:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def search_plants(query: str = "", category: str = "all") -> List[Dict[str, Any]]:
    results = FALLBACK_PLANTS
    category = (category or "all").lower()
    if category != "all":
        results = [plant for plant in results if plant.get("category") == category]

    if query:
        q = query.lower()
        results = [
            plant
            for plant in results
            if q in plant.get("name", "").lower()
            or q in plant.get("description", "").lower()
            or q in plant.get("disease", "").lower()
        ]

    return results


def predict_disease(plant_name: str = "") -> Dict[str, str]:
    name = (plant_name or "").lower()
    disease_map = {
        "tomato": {
            "disease": "Early Blight",
            "remedy": "Remove affected leaves and spray copper-based fungicide on the crop.",
        },
        "spinach": {
            "disease": "Downy Mildew",
            "remedy": "Improve airflow and use a recommended fungicide to keep leaves dry.",
        },
        "carrot": {
            "disease": "Leaf Spot",
            "remedy": "Remove infected foliage and ensure balanced irrigation to reduce stress.",
        },
        "cabbage": {
            "disease": "Clubroot",
            "remedy": "Use resistant seed varieties and avoid acidic soil with good drainage.",
        },
        "chilli": {
            "disease": "Anthracnose",
            "remedy": "Use disease-free seedlings and apply copper fungicide at the first sign of spots.",
        },
        "apple": {
            "disease": "Apple Scab",
            "remedy": "Prune canopy carefully and apply preventative orchard fungicides in spring.",
        },
        "mango": {
            "disease": "Powdery Mildew",
            "remedy": "Apply sulfur fungicide and maintain orchard sanitation to reduce spread.",
        },
        "banana": {
            "disease": "Sigatoka",
            "remedy": "Strip infected leaves and spray fungicide as recommended for banana plantations.",
        },
        "grapes": {
            "disease": "Downy Mildew",
            "remedy": "Reduce overhead irrigation and spray a systemic fungicide as needed.",
        },
        "orange": {
            "disease": "Canker",
            "remedy": "Prune infected shoots and apply citrus disease management chemicals.",
        },
    }

    for key, result in disease_map.items():
        if key in name:
            return result

    return {
        "disease": "Leaf Stress",
        "remedy": "Check irrigation, nutrition, and pest pressure before applying a disease treatment.",
    }


MODEL_DIRECTORY = os.path.join(os.path.dirname(__file__), "static", "models")
MODEL_CROPS = {
    "Apple": "सफरचंद",
    "Blueberry": "ब्लूबेरी",
    "Cherry_(including_sour)": "चेरी",
    "Corn_(maize)": "मका",
    "Grape": "द्राक्षे",
    "Orange": "संत्रे",
    "Peach": "पीच",
    "Pepper,_bell": "ढोबळी मिरची",
    "Potato": "बटाटा",
    "Raspberry": "रास्पबेरी",
    "Soybean": "सोयाबीन",
    "Squash": "स्क्वॅश",
    "Strawberry": "स्ट्रॉबेरी",
    "Tomato": "टोमॅटो",
}

MODEL_DISEASE_GUIDES = {
    "Apple_scab": (
        "अॅपल स्कॅब",
        "सफरचंदाच्या पानांवर किंवा फळांवर ऑलिव्ह-तपकिरी डाग दिसू शकतात.",
        "गळलेली पाने गोळा करा, झाडाची हवा खेळती ठेवा आणि बागायत तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Black_rot": (
        "ब्लॅक रॉट",
        "पानांवर तपकिरी डाग आणि फळांवर कुजण्याची लक्षणे दिसू शकतात.",
        "बाधित फळे व फांद्या काढून नष्ट करा आणि झाडाभोवती स्वच्छता ठेवा.",
    ),
    "Cedar_apple_rust": (
        "सीडर-अॅपल रस्ट",
        "पानांवर पिवळसर-केशरी ठिपके दिसू शकतात.",
        "बाधित पाने वेगळी करा आणि योग्य उपायांसाठी स्थानिक कृषी तज्ज्ञांना विचारा.",
    ),
    "Powdery_mildew": (
        "भुरी रोग",
        "पानांवर पांढऱ्या पिठासारखी बुरशी दिसू शकते.",
        "बाधित भाग काढा, हवा खेळती ठेवा आणि फवारणीपूर्वी तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Cercospora_leaf_spot Gray_leaf_spot": (
        "सेरकोस्पोरा / ग्रे लीफ स्पॉट",
        "मक्याच्या पानांवर करड्या किंवा तपकिरी लांबट डाग दिसू शकतात.",
        "पीक अवशेष व्यवस्थापित करा, पिकांची फेरपालट करा आणि शिफारस केलेले बियाणे वापरा.",
    ),
    "Common_rust_": (
        "कॉमन रस्ट",
        "मक्याच्या पानांवर गंजासारखे तपकिरी-लाल ठिपके दिसू शकतात.",
        "लक्षणे वाढत असल्यास कृषी अधिकाऱ्यांचा सल्ला घेऊन योग्य वाण आणि उपाय निवडा.",
    ),
    "Northern_Leaf_Blight": (
        "नॉर्दर्न लीफ ब्लाइट",
        "मक्याच्या पानांवर लांबट, करड्या-तपकिरी जखमा दिसू शकतात.",
        "पीक फेरपालट करा, बाधित अवशेष कमी करा आणि स्थानिक कृषी मार्गदर्शन घ्या.",
    ),
    "Esca_(Black_Measles)": (
        "एस्का (ब्लॅक मीजल्स)",
        "द्राक्षाच्या पानांवर पट्टे आणि फळांवर काळे ठिपके दिसू शकतात.",
        "बाधित वाळलेल्या फांद्या काढा, छाटणीची साधने स्वच्छ ठेवा आणि तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Leaf_blight_(Isariopsis_Leaf_Spot)": (
        "द्राक्षांचा लीफ ब्लाइट",
        "पानांवर तपकिरी डाग आणि वाळलेले भाग दिसू शकतात.",
        "बाधित पाने काढा, वेलीमध्ये हवा खेळती ठेवा आणि रोगनियंत्रणासाठी तज्ज्ञांना विचारा.",
    ),
    "Haunglongbing_(Citrus_greening)": (
        "सिट्रस ग्रीनिंग",
        "संत्र्याच्या पानांवर असमान पिवळेपणा आणि फळांमध्ये बदल दिसू शकतात.",
        "संशयित झाडाची कृषी अधिकाऱ्यांकडून तपासणी करा; कीडवाहक नियंत्रणासाठी अधिकृत सल्ला घ्या.",
    ),
    "Bacterial_spot": (
        "बॅक्टेरियल स्पॉट",
        "पानांवर किंवा फळांवर लहान काळे, पाणचट किंवा खरूजसारखे डाग दिसू शकतात.",
        "बाधित भाग हाताळल्यानंतर साधने स्वच्छ करा, पानांवर पाणी उडवणे टाळा आणि तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Early_blight": (
        "अर्ली ब्लाइट",
        "जुन्या पानांवर वर्तुळांसारखे तपकिरी डाग दिसू शकतात.",
        "बाधित पाने काढा, झाडांमध्ये हवा खेळती ठेवा आणि पानांवर पाणी साचू देऊ नका.",
    ),
    "Late_blight": (
        "लेट ब्लाइट",
        "पानांवर वेगाने वाढणारे गडद डाग आणि दमट हवेत पांढरट थर दिसू शकतो.",
        "बाधित झाडे वेगळी ठेवा आणि तातडीने कृषी तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Leaf_Mold": (
        "लीफ मोल्ड",
        "टोमॅटोच्या पानांवर पिवळे डाग आणि खालच्या बाजूला बुरशीसारखा थर दिसू शकतो.",
        "हवेचा वावर वाढवा, आर्द्रता कमी ठेवा आणि बाधित पाने काढा.",
    ),
    "Septoria_leaf_spot": (
        "सेप्टोरिया लीफ स्पॉट",
        "पानांवर लहान गोल तपकिरी डाग आणि मध्यभागी फिकट ठिपका दिसू शकतो.",
        "बाधित पाने काढा, जमिनीवर पाणी द्या आणि झाडांमध्ये योग्य अंतर ठेवा.",
    ),
    "Spider_mites Two-spotted_spider_mite": (
        "दोन ठिपक्यांचा कोळी-किडा",
        "पानांवर बारीक फिकट ठिपके, पिवळेपणा किंवा जाळीसारखे धागे दिसू शकतात.",
        "पानांच्या खालच्या बाजूची तपासणी करा आणि कीड नियंत्रणासाठी कृषी तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Target_Spot": (
        "टार्गेट स्पॉट",
        "पानांवर लक्ष्याच्या वर्तुळांसारखे तपकिरी डाग दिसू शकतात.",
        "बाधित पाने वेगळी करा, पानं ओली राहणे टाळा आणि झाडांमध्ये हवा खेळती ठेवा.",
    ),
    "Tomato_Yellow_Leaf_Curl_Virus": (
        "टोमॅटो यलो लीफ कर्ल विषाणू",
        "पाने पिवळी पडून वरच्या बाजूला वळू शकतात आणि वाढ खुंटू शकते.",
        "संशयित झाडे वेगळी ठेवा आणि विषाणू वाहक किडीच्या नियंत्रणासाठी तज्ज्ञांचा सल्ला घ्या.",
    ),
    "Tomato_mosaic_virus": (
        "टोमॅटो मोझॅक विषाणू",
        "पानांवर फिकट-गडद हिरवे ठिपकेदार नमुने आणि विकृत वाढ दिसू शकते.",
        "हात व साधने स्वच्छ ठेवा, बाधित झाडे वेगळी करा आणि कृषी अधिकाऱ्यांना विचारा.",
    ),
    "Leaf_scorch": (
        "लीफ स्कॉर्च",
        "स्ट्रॉबेरीच्या पानांच्या कडा तपकिरी होऊन वाळल्यासारख्या दिसू शकतात.",
        "पाणी आणि मातीतील ओलावा तपासा, बाधित पाने काढा आणि तज्ज्ञांकडून कारण निश्चित करा.",
    ),
    "healthy": (
        "निरोगी दिसणारे पान",
        "फोटोतील पान मॉडेलच्या प्रशिक्षणातील निरोगी पानांसारखे दिसते.",
        "नियमित निरीक्षण सुरू ठेवा; हे परिणाम रोग नसल्याची खात्री देत नाहीत.",
    ),
}


@lru_cache(maxsize=1)
def get_disease_interpreter() -> Interpreter:
    model_path = os.path.join(MODEL_DIRECTORY, "mobilenet_int8.tflite")
    interpreter = Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    return interpreter


@lru_cache(maxsize=1)
def get_disease_class_names() -> List[str]:
    labels_path = os.path.join(MODEL_DIRECTORY, "class_names.txt")
    with open(labels_path, encoding="utf-8") as labels_file:
        labels = [line.strip() for line in labels_file if line.strip()]
    if not labels:
        raise RuntimeError("The plant disease model has no class labels.")
    return labels


def _prediction_guide(class_name: str, score: float) -> Dict[str, Any]:
    crop_name, disease_name = class_name.split("___", 1)
    crop = MODEL_CROPS.get(crop_name)
    guide = MODEL_DISEASE_GUIDES.get(disease_name)
    if crop is None or guide is None:
        raise RuntimeError(f"No Marathi disease guide is configured for {class_name}.")

    marathi_name, information, care = guide
    english_name = disease_name.replace("_", " ").strip()
    return {
        "name": f"{marathi_name} ({english_name})",
        "crop": crop,
        "information": information,
        "care": care,
        "confidence": round(float(score) * 100, 1),
    }


def predict_image_diseases(image_file) -> List[Dict[str, Any]]:
    image_data = image_file.read()
    if not image_data:
        raise ValueError("कृपया फोटो निवडा.")

    try:
        with Image.open(BytesIO(image_data)) as uploaded_image:
            uploaded_image.verify()
        with Image.open(BytesIO(image_data)) as uploaded_image:
            if uploaded_image.format not in {"JPEG", "PNG"}:
                raise ValueError("कृपया JPG किंवा PNG फोटो निवडा.")
            if uploaded_image.width * uploaded_image.height > 20_000_000:
                raise ValueError("फोटोचे रिझोल्यूशन खूप मोठे आहे. कृपया छोटा फोटो निवडा.")
            image = uploaded_image.convert("RGB").resize(
                (224, 224),
                Image.Resampling.BILINEAR,
            )
    except Image.DecompressionBombError as error:
        raise ValueError("फोटोचे रिझोल्यूशन खूप मोठे आहे. कृपया छोटा फोटो निवडा.") from error
    except (UnidentifiedImageError, OSError) as error:
        raise ValueError("हा फोटो उघडता आला नाही. कृपया वैध JPG किंवा PNG फोटो निवडा.") from error

    input_details = get_disease_interpreter().get_input_details()[0]
    model_input = np.asarray(image, dtype=np.float32)[np.newaxis, ...]
    interpreter = get_disease_interpreter()
    interpreter.set_tensor(input_details["index"], model_input)
    interpreter.invoke()
    output_details = interpreter.get_output_details()[0]
    scores = interpreter.get_tensor(output_details["index"]).reshape(-1)
    class_names = get_disease_class_names()
    if scores.size != len(class_names) or not np.isfinite(scores).all():
        raise RuntimeError("The plant disease model returned invalid prediction scores.")

    top_indices = np.argsort(scores)[-3:][::-1]
    return [_prediction_guide(class_names[index], scores[index]) for index in top_indices]


@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        if not name or not email or not password:
            flash("Please fill all fields.")
            return render_template("register.html")

        try:
            save_user(name, email, generate_password_hash(password))
        except IntegrityError:
            flash("This email is already registered.")
            return render_template("register.html")
        except mysql.connector.Error:
            app.logger.exception("Could not save the new user to MySQL.")
            flash("Registration could not be saved. Check that MySQL is running and configured.")
            return render_template("register.html"), 503

        session["user_email"] = email
        flash("Registration successful.")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        try:
            user = get_user_by_email(email)
        except mysql.connector.Error:
            app.logger.exception("Could not look up the user in MySQL.")
            flash("Login is unavailable. Check that MySQL is running and configured.")
            return render_template("login.html"), 503

        if user and check_password_hash(user["password_hash"], password):
            session["user_email"] = user["email"]
            flash("Login successful.")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if "user_email" not in session:
        return redirect(url_for("login"))

    query = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "all").lower()
    plants = search_plants(query, category)
    return render_template("dashboard.html", plants=plants, query=query, category=category)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/plant/<int:plant_id>")
def plant_detail(plant_id: int):
    plant = next((item for item in FALLBACK_PLANTS if item["id"] == plant_id), None)
    if plant is None:
        abort(404)
    return render_template("plant_detail.html", plant=plant)


@app.route("/detect", methods=["GET", "POST"])
def detect():
    predictions = []
    message = None

    if request.method == "POST":
        image_file = request.files.get("image")
        if image_file is None:
            message = "कृपया रोग तपासण्यासाठी पानाचा फोटो अपलोड करा."
        else:
            try:
                predictions = predict_image_diseases(image_file)
            except ValueError as error:
                message = str(error)
            except Exception:
                app.logger.exception("Plant disease image inference failed.")
                message = "फोटोचे AI विश्लेषण करता आले नाही. कृपया पुन्हा प्रयत्न करा."

    return render_template(
        "detect.html",
        predictions=predictions,
        message=message,
    )


@app.errorhandler(RequestEntityTooLarge)
def handle_oversized_upload(error):
    return render_template(
        "detect.html",
        predictions=[],
        message="फोटो 8 MB पेक्षा लहान असावा.",
    ), 413


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
