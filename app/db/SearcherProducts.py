from sqlalchemy import select, func
from sqlalchemy.sql import Select
from .models.Product import Product
from . import db


class SearcherProducts:
    def __init__(self, term: str):
        self.term = term
        self._ts_query = func.plainto_tsquery("portuguese", self.term)

    def _search_without_rank(self, columns: list = []) -> Select[tuple[Product]]:

        select_target = columns or (Product,)
        stmt = select(*select_target).where(
            Product.ts_vector_product.bool_op("@@")(self._ts_query)
        )
        return stmt

    def _search_with_rank(
        self, columns: list = [], desc: bool = False
    ) -> Select[tuple[Product]]:
        stmt = self._search_without_rank(columns)
        stmt = stmt.order_by(
            func.ts_rank(Product.ts_vector_product, self._ts_query).desc()
            if desc
            else func.ts_rank(Product.ts_vector_product, self._ts_query)
        )

        return stmt

    def __call__(self, with_rank, limit: int, desc=False, columns=[]):
        data = db.session.execute(
            self._search_with_rank(columns=columns, desc=desc).limit(limit)
            if with_rank
            else self._search_without_rank(columns=columns).limit(limit)
        )
        return data
