CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plants (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    scientific_name VARCHAR(150),
    category ENUM('vegetable', 'fruit') NOT NULL,
    disease VARCHAR(200),
    disease_details TEXT,
    growth_duration VARCHAR(100),
    sowing_period VARCHAR(100),
    harvest_period VARCHAR(100),
    climate VARCHAR(100),
    soil_type VARCHAR(100),
    fertilizer VARCHAR(255),
    image_url VARCHAR(255),
    description TEXT
);

INSERT INTO plants (
    name,
    scientific_name,
    category,
    disease,
    disease_details,
    growth_duration,
    sowing_period,
    harvest_period,
    climate,
    soil_type,
    fertilizer,
    image_url,
    description
) VALUES
('Tomato', 'Solanum lycopersicum', 'vegetable', 'Early Blight', 'Fungal disease causing dark concentric leaf spots and lower leaf drop.', '90-110 days', 'January-March', 'May-July', 'Warm and sunny', 'Loamy soil', 'NPK 18:18:18 + compost', 'https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=800&q=80', 'Tomato is a high-value vegetable rich in vitamins and widely used in salads and sauces.'),
('Spinach', 'Spinacia oleracea', 'vegetable', 'Downy Mildew', 'Yellow patches on leaves with fluffy fungal growth underneath.', '35-45 days', 'October-December', 'November-February', 'Cool climate', 'Well-drained soil', 'Organic manure and micronutrient mix', 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=800&q=80', 'Spinach grows fast and is rich in iron, folate, and other nutrients.'),
('Carrot', 'Daucus carota', 'vegetable', 'Leaf Spot', 'Brown lesions with yellow halos appearing on leaves.', '70-80 days', 'June-August', 'September-November', 'Cool weather', 'Sandy loam', 'Potassium-rich fertilizer', 'https://images.unsplash.com/photo-1445282768818-728615cc910a?auto=format&fit=crop&w=800&q=80', 'Carrot is a common root crop known for its high beta-carotene content.'),
('Cabbage', 'Brassica oleracea', 'vegetable', 'Clubroot', 'Roots become swollen and plants wilt despite adequate watering.', '80-100 days', 'June-September', 'October-December', 'Cool climate', 'Moist, fertile soil', 'Balanced NPK with lime', 'https://images.unsplash.com/photo-1570586437263-ab629fccc818?auto=format&fit=crop&w=800&q=80', 'Cabbage is a leafy vegetable with high fibre and nutrition value.'),
('Chilli', 'Capsicum annuum', 'vegetable', 'Anthracnose', 'Sunken fruit spots with black lesions and decay.', '100-120 days', 'February-April', 'June-September', 'Warm climate', 'Loamy soil', 'Urea + phosphorus + potash', 'https://images.unsplash.com/photo-1588252303782-cb80119abd6d?auto=format&fit=crop&w=800&q=80', 'Chilli is valued for its heat and vibrant flavour in many cuisines.'),
('Apple', 'Malus domestica', 'fruit', 'Apple Scab', 'Dark olive lesions on leaves and fruit impacting quality.', '150-180 days', 'January-February', 'September-November', 'Temperate climate', 'Well-drained loam', 'Nitrogen and calcium sprays', 'https://images.unsplash.com/photo-1567306226416-28f0efdc88ce?auto=format&fit=crop&w=800&q=80', 'Apple is a major fruit crop grown in temperate regions for fresh consumption and processing.'),
('Mango', 'Mangifera indica', 'fruit', 'Powdery Mildew', 'White powdery coating on leaves, flowers, and young shoots.', '120-150 days', 'January-February', 'April-July', 'Tropical climate', 'Deep fertile soil', 'Organic compost and micronutrients', 'https://images.unsplash.com/photo-1553279768-865429fa0078?auto=format&fit=crop&w=800&q=80', 'Mango is a tropical fruit with high sugar content and rich aroma.'),
('Banana', 'Musa paradisiaca', 'fruit', 'Sigatoka', 'Yellow streaks and dark spots on leaves reducing photosynthesis.', '9-12 months', 'Year-round', 'Any season', 'Humid tropical climate', 'Rich loamy soil', 'Potash and nitrogen fertilizers', 'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=800&q=80', 'Banana is a staple fruit crop valued for its quick growth and high nutritional value.'),
('Grapes', 'Vitis vinifera', 'fruit', 'Downy Mildew', 'Cottony white fungal growth spreads rapidly on leaves and bunches.', '90-120 days', 'January-February', 'March-May', 'Warm and dry climate', 'Loamy and fertile soil', 'Balanced NPK with micronutrients', 'https://images.unsplash.com/photo-1515586000433-45406d8e6662?auto=format&fit=crop&w=800&q=80', 'Grapes are widely grown for fresh fruit, juice, and wine production.'),
('Orange', 'Citrus sinensis', 'fruit', 'Canker', 'Oily lesions with raised corky tissue on leaves and fruit.', '180-240 days', 'March-May', 'October-December', 'Subtropical climate', 'Well-drained sandy loam', 'Nitrogen and zinc foliar sprays', 'https://images.unsplash.com/photo-1547514701-42782101795e?auto=format&fit=crop&w=800&q=80', 'Orange is a citrus fruit that is rich in vitamin C and widely cultivated for fresh fruit markets.')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    image_url = VALUES(image_url);
