import time
import random
import httpx
from datetime import datetime


# НАСТРОЙКИ
# Адрес сервера Smart Home
BASE_URL = "http://localhost:4200"

# Данные пользователя Terrarium Monitor
EMAIL = "terrarium_owner@example.com"
PASSWORD = "secure_password123"
FULL_NAME = "Владелец Террариума"

# Название и тип устройства
DEVICE_NAME = "Террариум"
DEVICE_TYPE = "террариум"

# Интервал отправки показаний
SEND_INTERVAL = 10

# ХРАНЕНИЕ И ОБРАБОТКА ПОКАЗАНИЙ
recent_readings = []
MAX_READINGS = 20

def sort_readings(readings):
    """Сортировка показаний по температуре."""
    return sorted(readings, key=lambda item: item["temperature"])

def search_abnormal_readings(readings):
    """Поиск показаний с выходом за допустимые пределы."""
    return [
        item for item in readings
        if item["temperature"] < 25
        or item["temperature"] > 30
        or item["humidity"] < 65
        or item["humidity"] > 80
    ]

def select_normal_readings(readings):
    """Отбор показаний в допустимых пределах."""
    return [
        item for item in readings
        if 25 <= item["temperature"] <= 30
        and 65 <= item["humidity"] <= 80
    ]

def process_readings(temperature, humidity):
    """Сохранение и обработка последних показаний."""

    recent_readings.append({
        "time": datetime.now().strftime("%H:%M:%S"),
        "temperature": temperature,
        "humidity": humidity
    })

    if len(recent_readings) > MAX_READINGS:
        recent_readings.pop(0)

    sorted_data = sort_readings(recent_readings)
    abnormal_data = search_abnormal_readings(recent_readings)
    normal_data = select_normal_readings(recent_readings)

    print("\n[ALGORITHMS] Результаты обработки показаний:")
    print(f"[SORT] Количество записей после сортировки: {len(sorted_data)}")

    if sorted_data:
        print(
            f"[SORT] Минимальная температура: "
            f"{sorted_data[0]['temperature']} °C"
        )
        print(
            f"[SORT] Максимальная температура: "
            f"{sorted_data[-1]['temperature']} °C"
        )

    print(f"[SEARCH] Найдено аномальных показаний: {len(abnormal_data)}")
    print(f"[FILTER] Найдено нормальных показаний: {len(normal_data)}")
    print(f"[HISTORY] Всего записей в истории: {len(recent_readings)}")

# РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ
def register_user(client: httpx.Client):
    """Регистрирует пользователя, если он ещё не создан."""

    print("[1] Проверка регистрации пользователя...")

    response = client.post(
        "/auth/register",
        json={
            "email": EMAIL,
            "password": PASSWORD,
            "full_name": FULL_NAME
        }
    )

    if response.status_code == 201:
        print("[OK] Пользователь успешно зарегистрирован.")

    elif response.status_code == 409:
        print("[INFO] Пользователь уже существует.")

    else:
        print(
            f"[ERROR] Ошибка регистрации: "
            f"{response.status_code} - {response.text}"
        )
        raise SystemExit(1)


# АВТОРИЗАЦИЯ
def login_user(client: httpx.Client):
    """Выполняет вход и сохраняет cookies в HTTP-клиенте."""

    print("[2] Авторизация пользователя...")

    response = client.post(
        "/auth/login",
        json={
            "email": EMAIL,
            "password": PASSWORD
        }
    )

    if response.status_code == 200:
        print("[OK] Авторизация выполнена успешно.")

    else:
        print(
            f"[ERROR] Ошибка авторизации: "
            f"{response.status_code} - {response.text}"
        )
        raise SystemExit(1)


# ПОЛУЧЕНИЕ ИЛИ СОЗДАНИЕ УСТРОЙСТВА
def get_or_create_device(client: httpx.Client) -> str:
    """Получает существующее устройство или создаёт новое."""

    response = client.get(
        "/api/v1/devices/",
        params={"limit": 100}
    )

    if response.status_code != 200:
        print(f"[ERROR] Ошибка получения устройств: {response.text}")
        raise SystemExit(1)

    devices = response.json().get("data", [])

    for device in devices:
        if device.get("name") == DEVICE_NAME:
            device_id = device["id"]

            # При необходимости исправляем тип без вывода пользователю
            if device.get("device_type") != DEVICE_TYPE:
                update_response = client.patch(
                    f"/api/v1/devices/{device_id}",
                    json={"device_type": DEVICE_TYPE}
                )

                if update_response.status_code != 200:
                    print(
                        f"[ERROR] Ошибка настройки устройства: "
                        f"{update_response.text}"
                    )
                    raise SystemExit(1)

            print(f"[OK] Устройство '{DEVICE_NAME}' готово.")
            return device_id

    device_data = {
        "name": DEVICE_NAME,
        "device_type": DEVICE_TYPE,
        "location": "Комната с террариумом",
        "status": True,
        "value": 28.5,
        "humidity": 72.0,
        "description": "Виртуальный датчик температуры и влажности"
    }

    response = client.post(
        "/api/v1/devices/",
        json=device_data
    )

    if response.status_code not in (200, 201):
        print(f"[ERROR] Ошибка создания устройства: {response.text}")
        raise SystemExit(1)

    device_id = response.json()["id"]

    print(f"[OK] Устройство '{DEVICE_NAME}' создано.")

    return device_id



# ГЕНЕРАЦИЯ И ОТПРАВКА ТЕЛЕМЕТРИИ
def send_telemetry(client: httpx.Client, device_id: str):
    """Генерирует температуру и влажность и отправляет их в Smart Home."""

    # Генерация случайных показателей
    temperature = round(random.uniform(24.0, 32.0), 1)
    humidity = round(random.uniform(60.0, 85.0), 1)

    # Формирование данных телеметрии
    payload = {
        "device_id": device_id,
        "temperature": temperature,
        "humidity": humidity
    }

    # Отправка данных через интеграционный API
    response = client.post(
        "/api/v1/integrations/terrarium/telemetry",
        json=payload
    )

    if response.status_code == 200:

        result = response.json()
        process_readings(temperature, humidity)
        scenario = result.get("scenario", {})

        print(
            f"\n[OK] Телеметрия отправлена:"
            f" Температура = {temperature} °C,"
            f" Влажность = {humidity} %"
        )

        print(
            f"[SCENARIO] Статус обработки: "
            f"{scenario.get('status', 'неизвестен')}"
        )

        print(
            f"[SCENARIO] "
            f"{scenario.get('message', '')}"
        )

        # Вывод предупреждений, если показатели вышли за пределы
        warnings = scenario.get("warnings", [])

        if warnings:

            for warning in warnings:
                print(f"[WARNING] {warning}")

        else:
            print("[INFO] Отклонений микроклимата не обнаружено.")

    else:

        print(
            f"\n[ERROR] Ошибка отправки телеметрии:"
            f" {response.status_code} - {response.text}"
        )


# ЗАПУСК СИМУЛЯТОРА
if __name__ == "__main__":

    print("=" * 55)
    print("       ЗАПУСК СИМУЛЯТОРА TERRARIUM MONITOR")
    print("=" * 55)

    try:

        # Создаём HTTP-клиент с сохранением cookies
        with httpx.Client(
            base_url=BASE_URL,
            timeout=10.0
        ) as client:

            # 1. Регистрация пользователя
            register_user(client)

            # 2. Авторизация
            login_user(client)

            # 3. Получение или создание устройства
            device_id = get_or_create_device(client)

            # 4. Запуск мониторинга
            print("\n" + "=" * 55)
            print("МОНИТОРИНГ ЗАПУЩЕН")
            print("Передача данных выполняется каждые 10 секунд.")
            print("Для остановки нажмите Ctrl+C.")
            print("=" * 55)

            while True:

                send_telemetry(client, device_id)

                time.sleep(SEND_INTERVAL)

    except KeyboardInterrupt:

        print("\n[INFO] Симулятор остановлен пользователем.")

    except httpx.RequestError as error:

        print(f"\n[ERROR] Ошибка соединения с сервером: {error}")

    except Exception as error:

        print(f"\n[ERROR] Непредвиденная ошибка: {error}")
