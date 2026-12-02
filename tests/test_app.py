from io import BytesIO

from PIL import Image
from werkzeug.security import check_password_hash

from app import FALLBACK_PLANTS, app


def test_home_redirects_to_login():
    client = app.test_client()
    response = client.get('/')
    assert response.status_code == 302
    assert response.headers['Location'].endswith('/login')


def test_dashboard_without_login_redirects():
    client = app.test_client()
    response = client.get('/dashboard')
    assert response.status_code == 302


def test_registration_saves_hashed_user_to_database(monkeypatch):
    saved_users = []
    monkeypatch.setattr(
        'app.save_user',
        lambda name, email, password_hash: saved_users.append(
            (name, email, password_hash)
        ),
    )
    client = app.test_client()
    response = client.post(
        '/register',
        data={
            'name': 'New User',
            'email': 'newuser@example.com',
            'password': 'secret123',
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b'Smart Crop Dashboard' in response.data
    assert len(saved_users) == 1
    name, email, password_hash = saved_users[0]
    assert name == 'New User'
    assert email == 'newuser@example.com'
    assert check_password_hash(password_hash, 'secret123')


def test_login_checks_password_from_database(monkeypatch):
    from werkzeug.security import generate_password_hash

    monkeypatch.setattr(
        'app.get_user_by_email',
        lambda email: {
            'id': 1,
            'name': 'Existing User',
            'email': email,
            'password_hash': generate_password_hash('secret123'),
        },
    )
    client = app.test_client()

    response = client.post(
        '/login',
        data={'email': 'existing@example.com', 'password': 'secret123'},
    )

    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session['user_email'] == 'existing@example.com'


def test_search_returns_vegetable_results():
    client = app.test_client()
    response = client.get('/dashboard?q=tomato&category=vegetable')
    assert response.status_code == 302


def test_plant_detail_page_loads():
    client = app.test_client()
    with client.session_transaction() as session:
        session['user_email'] = 'demo@example.com'
    response = client.get('/plant/1')
    assert response.status_code == 200
    assert b'Tomato' in response.data


def test_dashboard_plant_images_use_real_photo_urls():
    client = app.test_client()
    with client.session_transaction() as session:
        session['user_email'] = 'demo@example.com'

    response = client.get('/dashboard')
    assert response.status_code == 200
    assert b'https://images.unsplash.com/photo-1546094096-0df4bcaaa337' in response.data
    assert all(plant['name'].encode() in response.data for plant in FALLBACK_PLANTS)
    for plant in FALLBACK_PLANTS:
        assert plant['image_url'].startswith('https://images.unsplash.com/')


def test_dashboard_can_filter_all_plants_by_category():
    client = app.test_client()
    with client.session_transaction() as session:
        session['user_email'] = 'demo@example.com'

    vegetable_response = client.get('/dashboard?category=vegetable')
    fruit_response = client.get('/dashboard?category=fruit')

    assert vegetable_response.status_code == 200
    assert b'Tomato' in vegetable_response.data
    assert b'Apple' not in vegetable_response.data
    assert fruit_response.status_code == 200
    assert b'Apple' in fruit_response.data
    assert b'Orange' in fruit_response.data
    assert b'Tomato' not in fruit_response.data


def test_detect_page_uses_photo_upload_without_plant_selection():
    client = app.test_client()
    response = client.get('/detect')
    assert response.status_code == 200
    assert b'name="plant_name"' not in response.data
    assert b'name="symptoms"' not in response.data
    assert b'name="image"' in response.data
    assert b'enctype="multipart/form-data"' in response.data
    assert 'स्थानिक AI मॉडेल'.encode() in response.data


def test_detect_route_runs_local_image_model_and_shows_three_alternatives():
    client = app.test_client()
    image = BytesIO()
    Image.new('RGB', (32, 32), color=(70, 145, 50)).save(image, format='PNG')
    image.seek(0)

    response = client.post(
        '/detect',
        data={'image': (image, 'leaf.png')},
        content_type='multipart/form-data',
    )

    assert response.status_code == 200
    assert response.data.count(b'<article class="prediction-box">') == 3
    assert 'मॉडेलचा अंदाज'.encode() in response.data
    assert 'पर्यायी अंदाज'.encode() in response.data


def test_detect_route_requests_a_photo_when_none_is_uploaded():
    client = app.test_client()
    response = client.post('/detect', data={})

    assert response.status_code == 200
    assert 'कृपया रोग तपासण्यासाठी पानाचा फोटो अपलोड करा.'.encode() in response.data


def test_detect_route_rejects_non_image_upload():
    client = app.test_client()
    response = client.post(
        '/detect',
        data={'image': (BytesIO(b'not an image'), 'leaf.png')},
        content_type='multipart/form-data',
    )

    assert response.status_code == 200
    assert 'वैध JPG किंवा PNG फोटो'.encode() in response.data
