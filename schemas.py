from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=0, le=120)

    @field_validator("name")
    @classmethod
    def name_must_not_be_only_spaces(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Имя должно содержать минимум 2 символа")
        return value


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    age: int | None = Field(default=None, ge=0, le=120)

    @model_validator(mode="after")
    def values_cannot_be_null(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} не может быть null")
        return self

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if value is not None:
            value = value.strip()
            if len(value) < 2:
                raise ValueError("Имя должно содержать минимум 2 символа")
        return value


class UserResponse(BaseModel):
    id: int
    name: str
    age: int

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)

    @field_validator("name")
    @classmethod
    def clean_product_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Название товара должно содержать минимум 2 символа")
        return value


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    price: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def values_cannot_be_null(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} не может быть null")
        return self

    @field_validator("name")
    @classmethod
    def clean_product_name(cls, value):
        if value is not None:
            value = value.strip()
            if len(value) < 2:
                raise ValueError("Название товара должно содержать минимум 2 символа")
        return value


class ProductResponse(BaseModel):
    id: int
    name: str
    price: float

    model_config = ConfigDict(from_attributes=True)


class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int

    model_config = ConfigDict(from_attributes=True)


class OrderCreate(BaseModel):
    user_id: int = Field(gt=0)
    items: list[OrderItemCreate] = Field(min_length=1)


class OrderUpdate(BaseModel):
    user_id: int | None = Field(default=None, gt=0)
    items: list[OrderItemCreate] | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def values_cannot_be_null(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} не может быть null")
        return self


class OrderResponse(BaseModel):
    id: int
    user_id: int
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)
