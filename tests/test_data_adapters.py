import json
import unittest
from unittest.mock import patch

from econ_mcp_server.bea import bea_get_dataset_list
from econ_mcp_server.bls import bls_get_series
from econ_mcp_server.data_sources import fred_search_series


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class AdapterTests(unittest.TestCase):
    @patch("econ_mcp_server.data_sources.urllib.request.urlopen")
    def test_fred_search_series(self, urlopen):
        urlopen.return_value = FakeResponse(
            {
                "seriess": [
                    {
                        "id": "CPIAUCSL",
                        "title": "CPI",
                        "frequency": "Monthly",
                        "units": "Index",
                        "seasonal_adjustment": "Seasonally Adjusted",
                    }
                ]
            }
        )

        result = fred_search_series("cpi", api_key="test")

        self.assertEqual(result["series"][0]["id"], "CPIAUCSL")

    @patch("econ_mcp_server.bls.urllib.request.urlopen")
    def test_bls_get_series(self, urlopen):
        urlopen.return_value = FakeResponse(
            {
                "status": "REQUEST_SUCCEEDED",
                "Results": {
                    "series": [
                        {
                            "seriesID": "LNS14000000",
                            "data": [
                                {
                                    "year": "2024",
                                    "period": "M01",
                                    "periodName": "January",
                                    "value": "3.7",
                                }
                            ],
                        }
                    ]
                },
            }
        )

        result = bls_get_series(["LNS14000000"], 2024, 2024)

        self.assertEqual(result["series"][0]["observations"][0]["date"], "2024-01-01")
        self.assertEqual(result["series"][0]["observations"][0]["value"], 3.7)

    @patch("econ_mcp_server.bea.urllib.request.urlopen")
    def test_bea_get_dataset_list(self, urlopen):
        urlopen.return_value = FakeResponse(
            {"BEAAPI": {"Results": {"Dataset": [{"DatasetName": "NIPA"}]}}}
        )

        result = bea_get_dataset_list(api_key="test")

        self.assertEqual(result["datasets"][0]["DatasetName"], "NIPA")


if __name__ == "__main__":
    unittest.main()

