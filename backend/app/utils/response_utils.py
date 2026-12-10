from fastapi.encoders import jsonable_encoder
from sqlalchemy import inspect

PRIVATE = {"password_hash", "token_hash", "token_family_id", "replaced_by"}


def serialize(value):
    if isinstance(value, dict):
        return {k: serialize(v) for k, v in value.items() if k not in PRIVATE}
    if isinstance(value, (list, tuple)):
        return [serialize(v) for v in value]
    if hasattr(value, "__table__"):
        return {
            c.key: serialize(getattr(value, c.key))
            for c in inspect(value).mapper.column_attrs
            if c.key not in PRIVATE
        }
    return jsonable_encoder(value)


def ok(data, message="Operation completed successfully"):
    return {"success": True, "message": message, "data": serialize(data)}
