from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2 import WKTElement

from app.db.models.user import User
from app.schemas.user import UserMeUpdateRequest
from app.utils.validators import validate_coordinate_pair


class UserService:
    async def update_me(self, *, session: AsyncSession, user: User, payload: UserMeUpdateRequest) -> User:
        if payload.name is not None:
            user.name = payload.name
        if payload.location_lat is not None:
            user.location_lat = payload.location_lat
        if payload.location_long is not None:
            user.location_long = payload.location_long
        if payload.farm_size is not None:
            user.farm_size = payload.farm_size
        if payload.aadhaar_hash is not None:
            user.aadhaar_hash = payload.aadhaar_hash
        try:
            validate_coordinate_pair(user.location_lat, user.location_long)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
        if user.location_lat is not None and user.location_long is not None:
            user.location_geom = WKTElement(f"POINT({user.location_long} {user.location_lat})", srid=4326)

        await session.commit()
        await session.refresh(user)
        return user
