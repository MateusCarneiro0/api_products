from sqlalchemy import select, func
from .models.Product import Product
from . import db


class SearcherProducts:
    def __init__(self, term: str):
        self.term = term
        self._ts_query = func.websearch_to_tsquery("portuguese", self.term)

    def _search_without_rank(self, columns: list =[]):

        select_target = columns or (Product,)
        stmt = select(*select_target).where(
            Product.ts_vector_product.bool_op("@@")(self._ts_query)
        )
        return stmt

    def _search_with_rank(self, columns: list = [], desc: bool = False):
        stmt = self._search_without_rank(columns)
        stmt = stmt.order_by(
            func.ts_rank(Product.ts_vector_product, self._ts_query).desc()
            if desc
            else func.ts_rank(Product.ts_vector_product, self._ts_query)
        )

        return stmt

    def __call__(self, with_rank,limit: int , columns=[]):
        data = db.session.execute(
            self._search_with_rank(columns=columns).limit(limit)
            if with_rank
            else self._search_without_rank(columns=columns).limit(limit)
        )
        return data