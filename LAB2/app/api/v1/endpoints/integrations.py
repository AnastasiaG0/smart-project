from datetime import datetime

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.database import get_db
from app.auth.dependencies import get_current_user
from app.core.cache import cache_service
from app.models.user import User
from app.schemas.telemetry import TerrariumTelemetry
from app.services.scenario_manager import process_terrarium_data


router = APIRouter()


@router.post(
    "/terrarium/telemetry",
    summary="Приём показаний виртуального датчика террариума",
    description=(
        "Принимает температуру и влажность, сохраняет показатели "
        "и запускает сценарий проверки микроклимата"
    )
)
async def receive_terrarium_telemetry(
    telemetry: TerrariumTelemetry,
    db=Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Проверяем корректность идентификатора
    if not ObjectId.is_valid(telemetry.device_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid device ID"
        )

    # Находим устройство текущего пользователя
    device = await db.devices.find_one({
        "_id": ObjectId(telemetry.device_id),
        "user_id": current_user.id,
        "deleted_at": None
    })

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Terrarium device not found"
        )

    if device.get("device_type") != "террариум":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device is not a terrarium"
        )

    # Сохраняем полученные показатели
    update_result = await db.devices.update_one(
        {"_id": ObjectId(telemetry.device_id)},
        {
            "$set": {
                "value": telemetry.temperature,
                "humidity": telemetry.humidity,
                "updated_at": datetime.utcnow()
            }
        }
    )

    # Очищаем кеш устройства и кеш списка устройств
    if update_result.modified_count:
        cache_service.delete(
            "devices:item",
            current_user.id,
            telemetry.device_id
        )

        cache_service.delete_pattern(
            f"devices:list:{current_user.id}:*"
        )


    # Запускаем сценарий обработки данных
    scenario_result = process_terrarium_data(
        telemetry.temperature,
        telemetry.humidity
    )

    # Возвращаем результат обработки
    return {
        "success": True,
        "device_id": telemetry.device_id,
        "temperature": telemetry.temperature,
        "humidity": telemetry.humidity,
        "scenario": scenario_result
    }
