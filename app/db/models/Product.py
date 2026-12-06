from .. import db
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, JSON, Float, Computed, Index
from sqlalchemy.dialects.postgresql import TSVECTOR


class Product(db.Model):
    __tablename__ = "products"

    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    descricao: Mapped[str] = mapped_column(String(250), nullable=False)
    imagem: Mapped[str] = mapped_column(String(900), nullable=True)
    categorias = mapped_column(JSON)
    link: Mapped[str] = mapped_column(String(150), nullable=True)
    preco: Mapped[float] = mapped_column(Float, nullable=False)
    categoria: Mapped[str] = mapped_column(String(2), nullable=False)
    alias: Mapped[str] = mapped_column(String(50), nullable=True)

    ts_vector_product: Mapped[str] = mapped_column(
        TSVECTOR(),
        Computed("to_tsvector('portuguese', nome || '' || descricao)", persisted=True),
    )

    __table_args__ = (
        Index(
            "ix_nome_descricao__tsvector", "ts_vector_product", postgresql_using="gin"
        ),
    )

    def to_dict(self) -> dict[str, str | int]:
        product = {
            "nome": self.nome,
            "id": self.id,
            "link": self.link,
            "imagem": self.imagem,
            "alias": self.alias,
            "categoria": self.categoria,
            "categorias": self.categorias,
            "descricao": self.descricao,
            "preco": self.preco,
        }
        return product

    def compare_dicts(self, product: dict) -> bool:
        try:
            dict_product = self.to_dict()
            for key in product:
                if key == "quantity":
                    continue
                if product[key] != dict_product[key]:
                    return False
            return True
        except KeyError:
            return False
