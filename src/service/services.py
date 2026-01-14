from models import CurrencyPriceCreate, CurrencyPriceRead
from data.sql_models import CurrencyPrice


class CurrencyService:
    def __init__(self, postgre_session) -> None:
        self.postgre_session = postgre_session

    async def save_currency_price(
        self, currency_price_data: CurrencyPriceCreate
    ) -> None:
        currency_price = CurrencyPrice(**currency_price_data.model_dump())
        self.postgre_session.add(currency_price)
        await self.postgre_session.commit()
