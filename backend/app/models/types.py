from sqlalchemy import Enum


def enum(cls):
    return Enum(
        cls,
        values_callable=lambda c: [v.value for v in c],
        native_enum=False,
        create_constraint=True,
        name=cls.__name__.lower(),
    )
