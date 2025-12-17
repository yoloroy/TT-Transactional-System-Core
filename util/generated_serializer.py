from decimal import Decimal
from datetime import datetime
from typing import Type

from rest_framework.fields import IntegerField, DecimalField, DateTimeField, CharField
from rest_framework.serializers import Serializer


_DEFAULT_META = {
    '_sample_int': 123,
    '_sample_Decimal': Decimal('123.45'),
    '_max_digits': 20,
    '_decimal_places': 2
}

_types_fields = {
    int: lambda meta: IntegerField(default=meta['_sample_int']),
    Decimal: lambda meta: DecimalField(
        meta['_max_digits'],
        meta['_decimal_places'],
        default=meta['_sample_Decimal']
    ),
    datetime: lambda meta: DateTimeField(),
    str: lambda meta: CharField(),
}


def generate_serializer(name: str, **kwargs: Type) -> Type:

    fields = {k: v for k, v in kwargs.items() if not k.startswith('_')}
    meta = _DEFAULT_META | {k: v for k, v in kwargs.items() if k.startswith('_')}

    return type(name, (Serializer,), {
        k: _types_fields[v](meta)
        for k, v in fields.items()
    })
