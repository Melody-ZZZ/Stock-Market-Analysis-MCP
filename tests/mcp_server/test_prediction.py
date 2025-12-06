"""Test predict_price tool"""

from mcp_server.schemas import PredictionOutput
from mcp_server.tools.predict_return import predict_price


def test_predict_price():
    """Test predict_price tool"""
    result = predict_price("META")

    assert isinstance(result, PredictionOutput)

    print(result)
