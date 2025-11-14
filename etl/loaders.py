from typing import Dict, Any, List, Optional
import pandas as pd
def _ensure_float(x):
    try:
        return float(x)
    except Exception:
        return None
def _ensure_int(x):
    try:
        return int(x)
    except Exception:
        return None
def parse_aggregated_transaction_v2(json_obj: Dict[str, Any], year: Optional[int]=None, quarter: Optional[str]=None) -> pd.DataFrame:
    records: List[Dict[str, Any]] = []
    data = json_obj.get("data") or {}
    txn_list = data.get("transactionData") or data.get("transactiondata") or []
    for item in txn_list:
        category = item.get("name") or item.get("category") or None
        for instr in item.get("paymentInstruments", []) or []:
            itype = instr.get("type")
            if itype is None:
                continue
            count = _ensure_int(instr.get("count"))
            amount = _ensure_float(instr.get("amount"))
            records.append({
                "year": year,
                "quarter": quarter,
                "payment_category": category,
                "instrument_type": itype,
                "count": count,
                "amount": amount
            })
    return pd.DataFrame.from_records(records)
def parse_map_hover_transaction(json_obj: Dict[str, Any], year: Optional[int]=None, quarter: Optional[str]=None) -> pd.DataFrame:
    records: List[Dict[str, Any]] = []
    data = json_obj.get("data") or {}
    hover = data.get("hoverData") or data.get("hover") or {}
    if isinstance(hover, dict) and hover:
        for k, v in hover.items():
            state_name = None
            count = None
            amount = None
            if isinstance(v, dict):
                state_name = v.get("name") or k
                metric = v.get("metric") or {}
                count = metric.get("count") or v.get("count") or v.get("totalCount") or None
                amount = metric.get("amount") or v.get("amount") or v.get("totalAmount") or None
            records.append({
                "year": year,
                "quarter": quarter,
                "state": state_name or k,
                "count": _ensure_int(count),
                "amount": _ensure_float(amount)
            })
        return pd.DataFrame.from_records(records)
    data_list = data.get("data") if isinstance(data.get("data"), list) else None
    if isinstance(data, list):
        data_list = data
    if data_list:
        for item in data_list:
            state_name = item.get("name") or item.get("state") or None
            count = item.get("count") or item.get("totalCount") or None
            amount = item.get("amount") or item.get("totalAmount") or None
            records.append({
                "year": year,
                "quarter": quarter,
                "state": state_name,
                "count": _ensure_int(count),
                "amount": _ensure_float(amount)
            })
        return pd.DataFrame.from_records(records)
    if isinstance(data, dict):
        skip_keys = {"from", "to", "responseTimestamp", "success", "code"}
        for k, v in data.items():
            if k in skip_keys:
                continue
            if isinstance(v, dict):
                state_name = v.get("name") or k
                count = v.get("count") or v.get("metric", {}).get("count")
                amount = v.get("amount") or v.get("metric", {}).get("amount")
                records.append({
                    "year": year,
                    "quarter": quarter,
                    "state": state_name,
                    "count": _ensure_int(count),
                    "amount": _ensure_float(amount)
                })
    return pd.DataFrame.from_records(records)
def parse_top_transaction(json_obj: Dict[str, Any], year: Optional[int]=None, quarter: Optional[str]=None) -> pd.DataFrame:
    records: List[Dict[str, Any]] = []
    data = json_obj.get("data") or {}
    for key in ("rank", "top", "data"):
        items = data.get(key) if isinstance(data, dict) else None
        if isinstance(items, list):
            for idx, it in enumerate(items, start=1):
                name = it.get("name") or it.get("entity") or None
                count = it.get("count") or it.get("totalCount") or None
                amount = it.get("amount") or it.get("totalAmount") or None
                records.append({
                    "year": year,
                    "quarter": quarter,
                    "rank": _ensure_int(it.get("rank") or idx),
                    "entity_name": name,
                    "count": _ensure_int(count),
                    "amount": _ensure_float(amount)
                })
            return pd.DataFrame.from_records(records)
    if isinstance(data, list):
        for idx, it in enumerate(data, start=1):
            name = it.get("name") or it.get("entity") or None
            count = it.get("count") or it.get("totalCount") or None
            amount = it.get("amount") or it.get("totalAmount") or None
            records.append({
                "year": year,
                "quarter": quarter,
                "rank": _ensure_int(it.get("rank") or idx),
                "entity_name": name,
                "count": _ensure_int(count),
                "amount": _ensure_float(amount)
            })
        return pd.DataFrame.from_records(records)
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, list):
                for idx, it in enumerate(v, start=1):
                    name = it.get("name") or it.get("entity") or None
                    count = it.get("count") or it.get("totalCount") or None
                    amount = it.get("amount") or it.get("totalAmount") or None
                    records.append({
                        "year": year,
                        "quarter": quarter,
                        "rank": _ensure_int(it.get("rank") or idx),
                        "entity_name": name,
                        "count": _ensure_int(count),
                        "amount": _ensure_float(amount)
                    })
                return pd.DataFrame.from_records(records)
    return pd.DataFrame.from_records(records)
