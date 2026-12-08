# Допустимые значения температуры и влажности
MIN_TEMPERATURE = 25.0
MAX_TEMPERATURE = 30.0

MIN_HUMIDITY = 65.0
MAX_HUMIDITY = 80.0


def process_terrarium_data(temperature: float, humidity: float) -> dict:
    """
    Проверяет показатели микроклимата террариума
    и формирует результат выполнения сценария
    """

    warnings = []

    # Проверка температуры
    if temperature < MIN_TEMPERATURE:
        warnings.append(
            f"Низкая температура: {temperature} °C "
            f"Минимальное значение: {MIN_TEMPERATURE} °C"
        )
    elif temperature > MAX_TEMPERATURE:
        warnings.append(
            f"Высокая температура: {temperature} °C "
            f"Максимальное значение: {MAX_TEMPERATURE} °C"
        )

    # Проверка влажности
    if humidity < MIN_HUMIDITY:
        warnings.append(
            f"Низкая влажность: {humidity} % "
            f"Минимальное значение: {MIN_HUMIDITY} %"
        )
    elif humidity > MAX_HUMIDITY:
        warnings.append(
            f"Высокая влажность: {humidity} % "
            f"Максимальное значение: {MAX_HUMIDITY} %"
        )

    # Формирование результата сценария
    if warnings:
        status = "warning"
        message = "Обнаружены отклонения параметров микроклимата"
    else:
        status = "normal"
        message = "Показатели микроклимата находятся в допустимых пределах"

    return {
        "status": status,
        "message": message,
        "warnings": warnings
    }
