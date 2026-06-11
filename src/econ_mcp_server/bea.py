from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BEA_API_URL = "https://apps.bea.gov/api/data"


class BeaDataError(RuntimeError):
    """Raised when BEA data cannot be retrieved."""


def _bea_api_key(api_key: str | None = None) -> str:
    key = api_key or os.environ.get("BEA_API_KEY")
    if not key:
        raise BeaDataError(
            "BEA_API_KEY is required for BEA requests. Set it in the environment "
            "or pass api_key explicitly."
        )
    return key


def _bea_get(params: dict[str, Any], api_key: str | None = None) -> dict[str, Any]:
    query = {key: value for key, value in params.items() if value is not None}
    query["UserID"] = _bea_api_key(api_key)
    query["ResultFormat"] = "JSON"

    url = f"{BEA_API_URL}?{urllib.parse.urlencode(query)}"
    request = urllib.request.Request(url, headers={"User-Agent": "macro-ai-lab/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise BeaDataError(f"BEA HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise BeaDataError(f"BEA request failed: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise BeaDataError("BEA returned a non-JSON response.") from exc

    if "BEAAPI" not in payload:
        raise BeaDataError("BEA response did not contain BEAAPI payload.")
    error = payload.get("BEAAPI", {}).get("Error")
    if error:
        raise BeaDataError(json.dumps(error))
    return payload["BEAAPI"]


def bea_get_dataset_list(api_key: str | None = None) -> dict[str, Any]:
    payload = _bea_get({"method": "GETDATASETLIST"}, api_key=api_key)
    return {"source": "BEA", "datasets": payload.get("Results", {}).get("Dataset", [])}


def bea_get_parameter_values(
    dataset_name: str,
    parameter_name: str,
    api_key: str | None = None,
) -> dict[str, Any]:
    payload = _bea_get(
        {
            "method": "GETPARAMETERVALUES",
            "datasetname": dataset_name,
            "ParameterName": parameter_name,
        },
        api_key=api_key,
    )
    return {"source": "BEA", "values": payload.get("Results", {}).get("ParamValue", [])}


def bea_get_data(dataset_name: str, parameters: dict[str, Any], api_key: str | None = None) -> dict[str, Any]:
    query = {"method": "GETDATA", "datasetname": dataset_name}
    query.update(parameters)
    payload = _bea_get(query, api_key=api_key)
    return {"source": "BEA", "dataset": dataset_name, "data": payload.get("Results", {}).get("Data", [])}

