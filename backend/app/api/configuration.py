from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.dependencies import admin_user, get_db
from app.models import User
from app.schemas import ConfigItemRequest
from app.services.audit import append_audit_log
from app.services.config_store import append_config_item, delete_config_item, read_config, write_config

router = APIRouter(prefix="/api/config", tags=["rules and configuration"])
ROUTE_CONFIG_NAMES = {
    "fraud-categories": "fraud-categories",
    "risk-rules": "risk-rules",
    "payment-indicators": "payment-indicators",
    "blacklist-sources": "blacklist-sources",
}


def _get(name: str):
    try:
        return read_config(name)
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=500, detail="Configuration file could not be read") from exc


def _write(name: str, payload: dict[str, object], user: User, db: Session):
    try:
        result = write_config(name, payload)
    except (OSError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    append_audit_log(db, user_id=user.id, action="config.update", target_type=name)
    db.commit()
    return result


def _add(name: str, payload: ConfigItemRequest, user: User, db: Session):
    try:
        result = append_config_item(name, payload.section, payload.item)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (OSError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    append_audit_log(db, user_id=user.id, action="config.item.add", target_type=name, target_id=str(payload.item.get("id", "")))
    db.commit()
    return result


def _delete(name: str, item_id: str, user: User, db: Session):
    try:
        result = delete_config_item(name, item_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Configuration item was not found") from exc
    except (OSError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Configuration item could not be removed") from exc
    append_audit_log(db, user_id=user.id, action="config.item.delete", target_type=name, target_id=item_id)
    db.commit()
    return result


@router.get("/fraud-categories")
def get_fraud_categories(_user: User = Depends(admin_user)):
    return _get(ROUTE_CONFIG_NAMES["fraud-categories"])


@router.put("/fraud-categories")
def put_fraud_categories(payload: dict[str, object], user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _write(ROUTE_CONFIG_NAMES["fraud-categories"], payload, user, db)


@router.post("/fraud-categories/items", status_code=status.HTTP_201_CREATED)
def add_fraud_category(payload: ConfigItemRequest, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _add(ROUTE_CONFIG_NAMES["fraud-categories"], payload, user, db)


@router.delete("/fraud-categories/items/{item_id}")
def remove_fraud_category(item_id: str, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _delete(ROUTE_CONFIG_NAMES["fraud-categories"], item_id, user, db)


@router.get("/risk-rules")
def get_risk_rules(_user: User = Depends(admin_user)):
    return _get(ROUTE_CONFIG_NAMES["risk-rules"])


@router.put("/risk-rules")
def put_risk_rules(payload: dict[str, object], user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _write(ROUTE_CONFIG_NAMES["risk-rules"], payload, user, db)


@router.post("/risk-rules/items", status_code=status.HTTP_201_CREATED)
def add_risk_rule(payload: ConfigItemRequest, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _add(ROUTE_CONFIG_NAMES["risk-rules"], payload, user, db)


@router.delete("/risk-rules/items/{item_id}")
def remove_risk_rule(item_id: str, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _delete(ROUTE_CONFIG_NAMES["risk-rules"], item_id, user, db)


@router.get("/payment-indicators")
def get_payment_indicators(_user: User = Depends(admin_user)):
    return _get(ROUTE_CONFIG_NAMES["payment-indicators"])


@router.put("/payment-indicators")
def put_payment_indicators(payload: dict[str, object], user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _write(ROUTE_CONFIG_NAMES["payment-indicators"], payload, user, db)


@router.post("/payment-indicators/items", status_code=status.HTTP_201_CREATED)
def add_payment_indicator(payload: ConfigItemRequest, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _add(ROUTE_CONFIG_NAMES["payment-indicators"], payload, user, db)


@router.delete("/payment-indicators/items/{item_id}")
def remove_payment_indicator(item_id: str, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _delete(ROUTE_CONFIG_NAMES["payment-indicators"], item_id, user, db)


@router.get("/blacklist-sources")
def get_blacklist_sources(_user: User = Depends(admin_user)):
    return _get(ROUTE_CONFIG_NAMES["blacklist-sources"])


@router.put("/blacklist-sources")
def put_blacklist_sources(payload: dict[str, object], user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _write(ROUTE_CONFIG_NAMES["blacklist-sources"], payload, user, db)


@router.post("/blacklist-sources/items", status_code=status.HTTP_201_CREATED)
def add_blacklist_source(payload: ConfigItemRequest, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _add(ROUTE_CONFIG_NAMES["blacklist-sources"], payload, user, db)


@router.delete("/blacklist-sources/items/{item_id}")
def remove_blacklist_source(item_id: str, user: User = Depends(admin_user), db: Session = Depends(get_db)):
    return _delete(ROUTE_CONFIG_NAMES["blacklist-sources"], item_id, user, db)


@router.get("/{config_name}")
def get_config_by_name(config_name: str, _user: User = Depends(admin_user)):
    name = ROUTE_CONFIG_NAMES.get(config_name)
    if name is None:
        raise HTTPException(status_code=404, detail="Configuration not found")
    return JSONResponse(content=_get(name))
