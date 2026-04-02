"""
Unit tests for CurateAI tools
"""

import pytest
import json
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import tools


class TestShopper:
    """Test shopper identification."""
    
    def test_identify_existing_shopper(self):
        result = tools.identify_shopper("@priya_styles")
        assert result["found"] == True
        assert result["shopper"]["name"] == "Priya Sharma"
        assert result["shopper"]["loyalty_tier"] == "Gold"
    
    def test_identify_shopper_without_at(self):
        result = tools.identify_shopper("rohan_fits")
        assert result["found"] == True
        assert result["shopper"]["name"] == "Rohan Mehta"
    
    def test_identify_nonexistent_shopper(self):
        result = tools.identify_shopper("@nonexistent_user")
        assert result["found"] == False
        assert result["otp_sent"] == True


class TestCatalog:
    """Test product catalog functions."""
    
    def test_search_catalog(self):
        result = tools.search_catalog("red ethnic")
        assert "count" in result
        assert "products" in result
        assert isinstance(result["products"], list)
    
    def test_search_by_category(self):
        result = tools.search_catalog("kurta", "ethnic wear")
        assert result["category_filter"] == "ethnic wear"
        assert result["count"] >= 0
    
    def test_get_product_details(self):
        result = tools.get_product_details("P001")
        assert result["found"] == True
        assert result["product"]["product_id"] == "P001"
        assert "price" in result["product"]
    
    def test_invalid_product(self):
        result = tools.get_product_details("INVALID")
        assert "error" in result


class TestPricing:
    """Test pricing and availability."""
    
    def test_get_product_availability(self):
        result = tools.get_product_availability("P001")
        assert result["product_id"] == "P001"
        assert "merchants" in result
        assert "best_deal" in result
    
    def test_get_best_deal(self):
        result = tools.get_best_deal("P001")
        assert result["product_id"] == "P001"
        assert "best_deal" in result
        deal = result["best_deal"]
        assert "merchant" in deal
        assert "final_price" in deal


class TestCart:
    """Test cart operations."""
    
    def test_add_to_cart(self):
        result = tools.add_to_cart("@priya_styles", "P001", quantity=1)
        assert result["success"] == True
        assert result["cart_size"] > 0
    
    def test_get_cart(self):
        tools.add_to_cart("@ananya_chic", "P002", quantity=2)
        result = tools.get_cart_contents("@ananya_chic")
        assert result["social_handle"] == "@ananya_chic"
        assert result["item_count"] > 0
        assert result["total"] > 0
    
    def test_clear_cart(self):
        tools.add_to_cart("@karan_style", "P003")
        result = tools.clear_cart("@karan_style")
        assert result["success"] == True
    
    def test_remove_from_cart(self):
        tools.add_to_cart("@dev_casual", "P001")
        result = tools.remove_from_cart("@dev_casual", "P001")
        assert result["success"] == True


class TestLoyalty:
    """Test loyalty program."""
    
    def test_get_loyalty_info(self):
        result = tools.get_loyalty_info("@priya_styles")
        assert result["social_handle"] == "@priya_styles"
        assert result["loyalty_tier"] == "Gold"
        assert result["reward_balance"] == 850
        assert "points_to_next_tier" in result


class TestRecommendations:
    """Test recommendations."""
    
    def test_get_recommendations(self):
        result = tools.get_shopper_recommendations("@priya_styles")
        assert result["social_handle"] == "@priya_styles"
        assert result["preferred_category"] == "ethnic wear"
        assert "recommendations" in result
        assert len(result["recommendations"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
