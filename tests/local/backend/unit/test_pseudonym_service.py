"""
Unit tests for pseudonym generation service

Tests the pseudonym generation system that creates random
adjective + animal combinations for participant anonymity.
"""

import pytest
from services.pseudonym_service import PseudonymService


class TestPseudonymGeneration:
    """Test pseudonym generation functionality"""
    
    def test_generate_pseudonym_returns_string(self):
        """Should return a string pseudonym"""
        pseudonym = PseudonymService.generate()
        assert isinstance(pseudonym, str)
    
    def test_generate_pseudonym_has_two_words(self):
        """Should return adjective + animal format"""
        pseudonym = PseudonymService.generate()
        words = pseudonym.split()
        assert len(words) == 2
    
    def test_generate_pseudonym_is_title_case(self):
        """Should be in Title Case format"""
        pseudonym = PseudonymService.generate()
        words = pseudonym.split()
        assert words[0][0].isupper()
        assert words[1][0].isupper()
    
    def test_generate_multiple_pseudonyms_are_different(self):
        """Should generate different pseudonyms on multiple calls"""
        pseudonyms = [PseudonymService.generate() for _ in range(10)]
        # At least some should be different (very high probability)
        assert len(set(pseudonyms)) > 1
    
    def test_generate_unique_pseudonym_excludes_existing(self):
        """Should not generate a pseudonym that already exists in the list"""
        existing = ["Green Porcupine", "Highland Manta", "Crimson Falcon"]
        pseudonym = PseudonymService.generate_unique(existing)
        assert pseudonym not in existing
    
    def test_generate_unique_pseudonym_with_empty_list(self):
        """Should work with empty existing list"""
        pseudonym = PseudonymService.generate_unique([])
        assert isinstance(pseudonym, str)
        assert len(pseudonym.split()) == 2
    
    def test_generate_unique_retries_until_unique(self):
        """Should retry generation until finding a unique pseudonym"""
        # Create a small pool to force retries
        existing = []
        for _ in range(5):
            pseudonym = PseudonymService.generate_unique(existing)
            existing.append(pseudonym)
        
        # All should be unique
        assert len(existing) == len(set(existing))
    
    def test_pseudonym_format_matches_examples(self):
        """Should match format of example pseudonyms from spec"""
        # Examples: "Green Porcupine", "Highland Manta", "Crimson Falcon"
        pseudonym = PseudonymService.generate()
        words = pseudonym.split()
        
        # Should have exactly 2 words
        assert len(words) == 2
        
        # Each word should start with capital letter
        assert words[0][0].isupper()
        assert words[1][0].isupper()
        
        # Rest should be lowercase
        assert words[0][1:].islower()
        assert words[1][1:].islower()


class TestPseudonymValidation:
    """Test pseudonym validation"""
    
    def test_is_valid_pseudonym_accepts_correct_format(self):
        """Should accept valid pseudonym format"""
        assert PseudonymService.is_valid("Green Porcupine")
        assert PseudonymService.is_valid("Highland Manta")
        assert PseudonymService.is_valid("Crimson Falcon")
    
    def test_is_valid_pseudonym_rejects_single_word(self):
        """Should reject single word"""
        assert not PseudonymService.is_valid("Green")
        assert not PseudonymService.is_valid("Porcupine")
    
    def test_is_valid_pseudonym_rejects_three_words(self):
        """Should reject three or more words"""
        assert not PseudonymService.is_valid("Green Big Porcupine")
    
    def test_is_valid_pseudonym_rejects_lowercase(self):
        """Should reject lowercase pseudonyms"""
        assert not PseudonymService.is_valid("green porcupine")
    
    def test_is_valid_pseudonym_rejects_all_caps(self):
        """Should reject all caps pseudonyms"""
        assert not PseudonymService.is_valid("GREEN PORCUPINE")
    
    def test_is_valid_pseudonym_rejects_empty_string(self):
        """Should reject empty string"""
        assert not PseudonymService.is_valid("")
    
    def test_is_valid_pseudonym_rejects_none(self):
        """Should reject None"""
        assert not PseudonymService.is_valid(None)


class TestPseudonymWordLists:
    """Test that word lists are properly configured"""
    
    def test_adjectives_list_exists(self):
        """Should have a list of adjectives"""
        adjectives = PseudonymService.get_adjectives()
        assert isinstance(adjectives, list)
        assert len(adjectives) > 0
    
    def test_animals_list_exists(self):
        """Should have a list of animals"""
        animals = PseudonymService.get_animals()
        assert isinstance(animals, list)
        assert len(animals) > 0
    
    def test_adjectives_are_strings(self):
        """All adjectives should be strings"""
        adjectives = PseudonymService.get_adjectives()
        assert all(isinstance(adj, str) for adj in adjectives)
    
    def test_animals_are_strings(self):
        """All animals should be strings"""
        animals = PseudonymService.get_animals()
        assert all(isinstance(animal, str) for animal in animals)
    
    def test_word_lists_provide_sufficient_combinations(self):
        """Should have enough combinations to avoid frequent collisions"""
        adjectives = PseudonymService.get_adjectives()
        animals = PseudonymService.get_animals()
        total_combinations = len(adjectives) * len(animals)
        
        # Should have at least 1000 possible combinations
        assert total_combinations >= 1000
