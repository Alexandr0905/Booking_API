import requests
from constants import BASE_URL
import pytest

class TestBooking:
    def test_create_booking(self, auth_session, booking_date):

        # создание бронирования
        create_data = booking_date()
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=create_data)
        assert create_booking.status_code == 200, "Ошибка при бронировании"

        # айди бронирования
        booking_id = create_booking.json().get("bookingid")
        assert booking_id is not None, "Идентификатор брони не найден в ответе"

        assert create_booking.json()["booking"]["firstname"] == create_data["firstname"], "Заданное имя не совпадает"
        assert create_booking.json()["booking"]["totalprice"] == create_data["totalprice"], "Заданная стоимость не совпадает"

        # получение бронирования по айди
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 200, "Бронь не найдена"
        assert get_booking.json()["lastname"] == create_data["lastname"], "Заданная фамилия не совпадает"


        # put запрос на изменение данных
        put_date = booking_date()

        put_booking = auth_session.put(f"{BASE_URL}/booking/{booking_id}", json=put_date)
        assert put_booking.status_code == 200, "Данные не обновлены - ошибка"
        assert put_booking.json()["firstname"] == put_date["firstname"], "Имя не изменилось"
        assert put_booking.json()["totalprice"] == put_date["totalprice"], "Прайс не изменился"
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 200, "PUT"

        # patch запрос
        new_date = booking_date()
        patch_date = {
            "firstname": new_date["firstname"],
            "additionalneeds": new_date["additionalneeds"]
        }

        patch_booking = auth_session.patch(f"{BASE_URL}/booking/{booking_id}", json=patch_date)
        assert patch_booking.status_code == 200, "Изменения не внесены"
        assert patch_booking.json()["firstname"] == patch_date["firstname"], "Имя не изменилось"
        assert patch_booking.json()["additionalneeds"] == patch_date["additionalneeds"], "Доп не изменился"
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 200, "PATCH"

        # удаление бронирования
        delete_booking = auth_session.delete(f"{BASE_URL}/booking/{booking_id}")
        assert delete_booking.status_code == 201, "Бронь не удалена"

        # проверка удаления
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 404, "Бронь не удалена"

    def test_post_invalid_data(self, auth_session, booking_date):
        data = booking_date()
        data["firstname"] = 123
        post_booking = auth_session.post(f"{BASE_URL}/booking", json=data)
        assert post_booking.status_code == 500, "Проходит неправильный тип значений"

    def test_post_missing_field(self, auth_session, booking_date):
        data = booking_date()
        del data["firstname"]
        post_booking = auth_session.post(f"{BASE_URL}/booking", json=data)
        assert post_booking.status_code == 500, "АПИ похуй на проебаную переменную"

    def test_get_not_existing_booking(self, auth_session, booking_date):
        get_booking = auth_session.get(f"{BASE_URL}/booking/9999999")
        assert get_booking.status_code == 404, "Какого то хуя есть такое бронирование"

    def test_put_not_existing_booking(self, auth_session, booking_date):
        put_booking = auth_session.put(f"{BASE_URL}/booking/9999999", json=booking_date())
        assert put_booking.status_code == 405, "Метод PUT на несуществующую бронь"

    def test_put_without_auth(self, auth_session, booking_date):
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_date())
        booking_id = create_booking.json().get("bookingid")

        put_booking = requests.put(f"{BASE_URL}/booking/{booking_id}", json=booking_date())
        assert put_booking.status_code == 403, "Метод PUT без авторизации"

    def test_patch_without_auth(self, auth_session, booking_date):
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_date())
        booking_id = create_booking.json().get("bookingid")

        patch_booking = requests.patch(f"{BASE_URL}/booking/{booking_id}", json=booking_date())
        assert patch_booking.status_code == 403, "Метод PATCH без авторизации"

    def test_patch_invalid_data(self, auth_session, booking_date):
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_date())
        booking_id = create_booking.json().get("bookingid")

        patch_booking = auth_session.patch(f"{BASE_URL}/booking/{booking_id}", json={"firstname": True, "lastname": 1234})
        assert patch_booking.status_code == 200, "Метод PATCH принимает невалидные данные и двухсотит - проблемы с валидацией апи"

    def test_del_without_auth(self, auth_session, booking_date):
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_date())
        booking_id = create_booking.json().get("bookingid")

        del_booking = requests.delete(f"{BASE_URL}/booking/{booking_id}")
        assert del_booking.status_code == 403, "Метод DELETE без авторизации"

    def test_del_not_existing_booking(self, auth_session, booking_date):
        del_booking = auth_session.delete(f"{BASE_URL}/booking/234567898765")
        assert del_booking.status_code == 405, "Метод DELETE с несуществующим ID"

