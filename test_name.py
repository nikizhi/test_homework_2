import pytest
import requests
from pydantic import BaseModel, Field, field_validator, EmailStr

class GeoModel(BaseModel):
    lat: str = Field(description="Широта", min_length=1, max_length=20)
    lng: str = Field(description="Долгота", min_length=1, max_length=20)

    @field_validator('lat', 'lng')
    @classmethod
    def validate_coords(cls, v: str) -> str:
        try:
            float(v)
        except ValueError:
            raise ValueError('Координаты должны быть числовыми строками')
        return v

class AddressModel(BaseModel):
    street: str = Field(description="Улица", min_length=1)
    suite: str = Field(description="Квартира/офис", min_length=1)
    city: str = Field(description="Город", min_length=1)
    zipcode: str = Field(description="Почтовый индекс", min_length=5, max_length=12)
    geo: GeoModel

class CompanyModel(BaseModel):
    name: str = Field(description="Название компании", min_length=1)
    catchPhrase: str = Field(description="Слоган", min_length=1)
    bs: str = Field(description="Сфера бизнеса", min_length=1)

class UserModel(BaseModel):
    id: int = Field(description="ID пользователя", gt=0, le=100)
    name: str = Field(description="Полное имя", min_length=2, max_length=50)
    username: str = Field(description="Никнейм", min_length=2, max_length=50)
    email: EmailStr = Field(description="Электронная почта")
    address: AddressModel
    phone: str = Field(description="Телефон", min_length=5)
    website: str = Field(description="Сайт", min_length=3)
    company: CompanyModel


@pytest.mark.parametrize("user_id", range(1, 11))
def test_user_schema_validation(base_url, user_id):
    # Отправка запроса
    response = requests.get(f"{base_url}/{user_id}")
    assert response.status_code == 200, f"Ошибка при запросе {user_id}"
    
    # Валидация данных
    user_data = response.json()
    try:
        UserModel.model_validate(user_data)
    except Exception as e:
        pytest.fail(f"Валидация не прошла для {user_id}: {e}")
