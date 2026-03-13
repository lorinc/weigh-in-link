"""
Pseudonym generation service

Generates random adjective + animal pseudonyms for participant anonymity.
"""

import random
from typing import List, Optional


class PseudonymService:
    """Service for generating and validating pseudonyms"""
    
    _ADJECTIVES = [
        "Amber", "Ancient", "Autumn", "Black", "Blue", "Bold", "Brave", "Bright",
        "Bronze", "Calm", "Chilly", "Cloudy", "Coral", "Cosmic", "Cozy", "Crystal",
        "Dawn", "Desert", "Dragon", "Drifting", "Dusk", "Dusty", "Ember", "Fairy",
        "Fallen", "Fiery", "Floral", "Flying", "Forest", "Frosty", "Ghost", "Gentle",
        "Glimmer", "Glowing", "Golden", "Grand", "Green", "Hidden", "Icy", "Iron",
        "Light", "Lucky", "Lunar", "Magic", "Merry", "Midnight", "Misty", "Moon",
        "Moonlit", "Mossy", "Mystic", "Noble", "Ocean", "Orange", "Pale", "Pearl",
        "Pine", "Pink", "Purple", "Quiet", "Racing", "Rainy", "Red", "Rising",
        "River", "Rocky", "Rosy", "Royal", "Rune", "Sandy", "Secret", "Shadow",
        "Shining", "Silver", "Sleepy", "Smoky", "Snowy", "Solar", "Spring", "Starry",
        "Steel", "Stone", "Stormy", "Summer", "Sunny", "Swift", "Thorny", "Thunder",
        "Twilight", "Velvet", "Warm", "White", "Wild", "Windblown", "Windy", "Winter",
        "Wise", "Woodland", "Yellow", "Young"
    ]

    _ANIMALS = [
        "Acorn", "Apple", "Badger", "Bear", "Bee", "Berry", "Bird", "Blossom",
        "Boar", "Brook", "Bunny", "Castle", "Cat", "Cedar", "Cherry", "Cloud",
        "Clover", "Comet", "Coral", "Crown", "Crystal", "Daisy", "Dandelion", "Deer",
        "Dragon", "Dream", "Eagle", "Ember", "Falcon", "Fern", "Field", "Fire",
        "Firefly", "Flower", "Forest", "Fox", "Frog", "Galaxy", "Garden", "Gem",
        "Ghost", "Giant", "Globe", "Hare", "Hawk", "Heart", "Hill", "Honey",
        "Horse", "Island", "Ivy", "Jewel", "King", "Kitten", "Lake", "Lantern",
        "Leaf", "Lemon", "Leopard", "Lily", "Lion", "Maple", "Meadow", "Mermaid",
        "Moon", "Moss", "Mountain", "Mouse", "Oak", "Ocean", "Owl", "Panda",
        "Panther", "Pebble", "Petal", "Phoenix", "Pine", "Planet", "Pond", "Pony",
        "Porcupine", "Queen", "Rabbit", "Rainbow", "Raven", "River", "Robin", "Rose",
        "Ruby", "Shell", "Star", "Stone", "Sun", "Tiger", "Tulip", "Unicorn",
        "Valley", "Willow", "Wolf", "Wizard"
    ]
    
    @classmethod
    def generate(cls) -> str:
        """
        Generate a random pseudonym in the format "Adjective Animal"
        
        Returns:
            str: A pseudonym like "Green Porcupine"
        """
        adjective = random.choice(cls._ADJECTIVES)
        animal = random.choice(cls._ANIMALS)
        return f"{adjective} {animal}"
    
    @classmethod
    def generate_unique(cls, existing_pseudonyms: List[str], max_attempts: int = 100) -> str:
        """
        Generate a unique pseudonym not in the existing list
        
        Args:
            existing_pseudonyms: List of pseudonyms already in use
            max_attempts: Maximum number of generation attempts
            
        Returns:
            str: A unique pseudonym
            
        Raises:
            RuntimeError: If unable to generate unique pseudonym after max_attempts
        """
        existing_set = set(existing_pseudonyms)
        
        for _ in range(max_attempts):
            pseudonym = cls.generate()
            if pseudonym not in existing_set:
                return pseudonym
        
        raise RuntimeError(
            f"Unable to generate unique pseudonym after {max_attempts} attempts. "
            f"Consider expanding word lists."
        )
    
    @classmethod
    def is_valid(cls, pseudonym: Optional[str]) -> bool:
        """
        Validate pseudonym format
        
        Args:
            pseudonym: The pseudonym to validate
            
        Returns:
            bool: True if valid format, False otherwise
        """
        if not pseudonym or not isinstance(pseudonym, str):
            return False
        
        words = pseudonym.split()
        
        if len(words) != 2:
            return False
        
        adjective, animal = words
        
        # Check Title Case format
        if not (adjective[0].isupper() and adjective[1:].islower()):
            return False
        
        if not (animal[0].isupper() and animal[1:].islower()):
            return False
        
        return True
    
    @classmethod
    def get_adjectives(cls) -> List[str]:
        """
        Get the list of available adjectives
        
        Returns:
            List[str]: List of adjectives
        """
        return cls._ADJECTIVES.copy()
    
    @classmethod
    def get_animals(cls) -> List[str]:
        """
        Get the list of available animals
        
        Returns:
            List[str]: List of animals
        """
        return cls._ANIMALS.copy()
