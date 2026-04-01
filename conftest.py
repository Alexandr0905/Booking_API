import requests
import pytest
from faker import Faker
from constants import BASE_URL, HEADERS

faker = Faker()

@pytest.fixture(scope="session")
def auth_session():
    session = requests.Session()
    session.headers.update(HEADERS)

    response = requests.post(f"{BASE_URL}/auth", headers=HEADERS, json = {"username": "admin", "password": "password123"})
    assert response.status_code == 200, "Ошибка авторизации"

    token = response.json().get("token")
    assert token is not None, "Отсутствие токена"

    session.headers.update({"Cookie": f"token={token}"})
    return session


@pytest.fixture
def booking_date():
    def _generate():
        return {
            "firstname": faker.first_name(),
            "lastname": faker.last_name(),
            "totalprice": faker.random_int(100, 10000),
            "depositpaid": faker.boolean(),
            "bookingdates": {
                "checkin": faker.date_between("today", "+7d").isoformat(),
                "checkout": faker.date_between("+8d", "+14d").isoformat()
            },
            "additionalneeds": faker.random_element(["Breakfast", "WiFi", "Parking", "Piano"])
        }
    return _generate

# @pytest.fixture
# def booking_date():
#     return {
#         "firstname": faker.first_name(),
#         "lastname": faker.last_name(),
#         "totalprice": faker.random_int(100, 10000),
#         "depositpaid": faker.boolean(),
#         "bookingdates": {
#             "checkin": faker.date_between("today", "+7d").isoformat(),
#             "checkout": faker.date_between("+8d", "+14d").isoformat()
#         },
#         "additionalneeds": faker.random_element(["Breakfast", "WiFi", "Parking", "Piano"])
#     }