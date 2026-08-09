import json
import unittest
from unittest.mock import patch

from econ_mcp_server.global_data import (
    eurostat_get_series,
    imf_get_series,
    oecd_get_series,
    world_bank_get_series,
)


class _Response:
    def __init__(self, payload: bytes):
        self.payload = payload
        self.headers = {"Content-Length": str(len(payload))}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _amount: int = -1) -> bytes:
        return self.payload


def _json_response(payload):
    return _Response(json.dumps(payload).encode("utf-8"))


class GlobalDataAdapterTests(unittest.TestCase):
    @patch("econ_mcp_server.global_data.urllib.request.urlopen")
    def test_world_bank_normalizes_country_observations(self, urlopen):
        urlopen.return_value = _json_response(
            [
                {"page": 1, "pages": 1, "total": 2, "lastupdated": "2026-07-01"},
                [
                    {
                        "indicator": {"id": "NY.GDP.MKTP.KD.ZG", "value": "GDP growth"},
                        "country": {"value": "United States"},
                        "countryiso3code": "USA",
                        "date": "2021",
                        "value": 5.9,
                    },
                    {
                        "indicator": {"id": "NY.GDP.MKTP.KD.ZG", "value": "GDP growth"},
                        "country": {"value": "United States"},
                        "countryiso3code": "USA",
                        "date": "2020",
                        "value": -2.2,
                    },
                ],
            ]
        )

        result = world_bank_get_series(
            "NY.GDP.MKTP.KD.ZG", ["USA"], "2020-01-01", "2021-12-31"
        )

        self.assertEqual(result["provider"], "world_bank")
        self.assertEqual([row["date"] for row in result["observations"]], ["2020", "2021"])
        self.assertIn("date=2020%3A2021", result["metadata"]["source_url"])

    @patch("econ_mcp_server.global_data.urllib.request.urlopen")
    def test_imf_normalizes_indicator_country_period_tree(self, urlopen):
        urlopen.return_value = _json_response(
            {
                "values": {"NGDP_RPCH": {"USA": {"2020": -2.2, "2021": 5.8}}},
                "api": {
                    "indicators": {
                        "NGDP_RPCH": {
                            "label": "Real GDP growth",
                            "unit": "Percent",
                            "dataset": "WEO",
                        }
                    }
                },
            }
        )

        result = imf_get_series("NGDP_RPCH", ["USA"], "2020", "2021")

        self.assertEqual(result["provider"], "imf")
        self.assertEqual(result["dataset"], "WEO")
        self.assertEqual(result["observations"][1]["value"], 5.8)
        self.assertIn("periods=2020%2C2021", result["metadata"]["source_url"])

    @patch("econ_mcp_server.global_data.urllib.request.urlopen")
    def test_oecd_normalizes_sdmx_csv(self, urlopen):
        urlopen.return_value = _Response(
            b"STRUCTURE,STRUCTURE_ID,ACTION,FREQ,REF_AREA,MEASURE,"
            b"TIME_PERIOD,OBS_VALUE,OBS_STATUS\n"
            b"dataflow,DF_TEST,I,A,USA,GDP,2024,2.5,A\n"
        )

        result = oecd_get_series("OECD.TEST,DSD_TEST@DF_TEST", "A.USA.GDP", "2024", "2024")

        self.assertEqual(result["provider"], "oecd")
        self.assertEqual(result["observations"][0]["country"], "USA")
        self.assertEqual(result["observations"][0]["value"], 2.5)

    @patch("econ_mcp_server.global_data.urllib.request.urlopen")
    def test_eurostat_normalizes_sparse_jsonstat_cube(self, urlopen):
        urlopen.return_value = _json_response(
            {
                "label": "Test dataset",
                "id": ["freq", "geo", "time"],
                "size": [1, 2, 2],
                "dimension": {
                    "freq": {"category": {"index": {"A": 0}}},
                    "geo": {"category": {"index": {"DE": 0, "FR": 1}}},
                    "time": {"category": {"index": {"2023": 0, "2024": 1}}},
                },
                "value": {"0": 1.1, "3": 2.2},
                "status": {"3": "p"},
            }
        )

        result = eurostat_get_series("tec00115", {"geo": "DE", "freq": "A"}, "2023", "2024")

        self.assertEqual(result["provider"], "eurostat")
        self.assertEqual(result["observations"][0]["dimensions"]["geo"], "DE")
        self.assertEqual(result["observations"][1]["dimensions"]["time"], "2024")
        self.assertEqual(result["observations"][1]["status"], "p")
        self.assertIn("geo=DE", result["metadata"]["source_url"])

    @patch("econ_mcp_server.global_data.urllib.request.urlopen")
    def test_eurostat_expands_multi_value_filters_into_valid_requests(self, urlopen):
        urlopen.return_value = _json_response(
            {
                "id": ["geo", "time"],
                "size": [1, 1],
                "dimension": {
                    "geo": {"category": {"index": {"DE": 0}}},
                    "time": {"category": {"index": {"2024": 0}}},
                },
                "value": [1.0],
            }
        )

        result = eurostat_get_series("tec00115", {"geo": ["DE", "FR"]}, "2024", "2024")

        self.assertEqual(urlopen.call_count, 2)
        self.assertEqual(result["metadata"]["request_count"], 2)


if __name__ == "__main__":
    unittest.main()
