"""Test stock performance analytics tool"""

from mcp_server.tools.performance_analytics import analyze_outperformance


def test_fetch_prices():
    """Test analyze_outperformance function"""
    results = analyze_outperformance(start_date="2025-11-07", end_date="2025-11-20")
    print(results)
