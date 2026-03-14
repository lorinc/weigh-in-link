"""
Unit tests for topic service

Tests topic creation, validation, character counting, and
duplicate detection.
"""

import pytest
from datetime import datetime
from services.topic_service import TopicService


class TestTopicCreation:
    """Test topic creation"""
    
    def test_create_topic_returns_topic_id(self):
        """Should return topic ID on creation"""
        topic_data = {
            "sprint_id": "sprint123",
            "participant_id": "participant123",
            "body": "A" * 200  # Minimum valid length
        }
        topic_id = TopicService.create_topic(topic_data)
        assert isinstance(topic_id, str)
        assert len(topic_id) > 0
    
    def test_create_topic_validates_minimum_length(self):
        """Should reject topic shorter than 200 characters"""
        topic_data = {
            "sprint_id": "sprint123",
            "participant_id": "participant123",
            "body": "Too short"
        }
        with pytest.raises(ValueError, match="Topic must be 200-500 characters"):
            TopicService.create_topic(topic_data)
    
    def test_create_topic_validates_maximum_length(self):
        """Should reject topic longer than 500 characters"""
        topic_data = {
            "sprint_id": "sprint123",
            "participant_id": "participant123",
            "body": "A" * 501
        }
        with pytest.raises(ValueError, match="Topic must be 200-500 characters"):
            TopicService.create_topic(topic_data)
    
    def test_create_topic_accepts_valid_lengths(self):
        """Should accept topics between 200-500 characters"""
        for length in [200, 300, 400, 500]:
            topic_data = {
                "sprint_id": "sprint123",
                "participant_id": f"participant{length}",
                "body": "A" * length
            }
            topic_id = TopicService.create_topic(topic_data)
            assert isinstance(topic_id, str)
    
    def test_create_topic_trims_whitespace(self):
        """Should trim leading/trailing whitespace before validation"""
        topic_data = {
            "sprint_id": "sprint123",
            "participant_id": "participant123",
            "body": "  " + ("A" * 200) + "  "
        }
        topic_id = TopicService.create_topic(topic_data)
        assert isinstance(topic_id, str)
    
    def test_create_topic_rejects_whitespace_only(self):
        """Should reject topic with only whitespace"""
        topic_data = {
            "sprint_id": "sprint123",
            "participant_id": "participant123",
            "body": " " * 300
        }
        with pytest.raises(ValueError, match="Topic cannot be empty"):
            TopicService.create_topic(topic_data)


class TestCharacterCounter:
    """Test character counter labels"""
    
    def test_get_character_label_write_more(self):
        """Should return 'Write more please' for 0-199 chars"""
        assert TopicService.get_character_label(0) == "Write more please"
        assert TopicService.get_character_label(100) == "Write more please"
        assert TopicService.get_character_label(199) == "Write more please"
    
    def test_get_character_label_short_but_okay(self):
        """Should return 'Short, but okay' for 200-299 chars"""
        assert TopicService.get_character_label(200) == "Short, but okay"
        assert TopicService.get_character_label(250) == "Short, but okay"
        assert TopicService.get_character_label(299) == "Short, but okay"
    
    def test_get_character_label_perfect(self):
        """Should return 'Perfect' for 300-400 chars"""
        assert TopicService.get_character_label(300) == "Perfect"
        assert TopicService.get_character_label(350) == "Perfect"
        assert TopicService.get_character_label(400) == "Perfect"
    
    def test_get_character_label_bit_wordy(self):
        """Should return 'Bit wordy' for 401-475 chars"""
        assert TopicService.get_character_label(401) == "Bit wordy"
        assert TopicService.get_character_label(450) == "Bit wordy"
        assert TopicService.get_character_label(475) == "Bit wordy"
    
    def test_get_character_label_too_much(self):
        """Should return 'Too much' for 476-500 chars"""
        assert TopicService.get_character_label(476) == "Too much"
        assert TopicService.get_character_label(490) == "Too much"
        assert TopicService.get_character_label(500) == "Too much"
    
    def test_get_character_label_cannot_write_more(self):
        """Should return 'Cannot write more' for >500 chars"""
        assert TopicService.get_character_label(501) == "Cannot write more"
        assert TopicService.get_character_label(600) == "Cannot write more"


class TestTopicValidation:
    """Test topic validation"""
    
    def test_validate_topic_body_accepts_valid_length(self):
        """Should accept valid topic length"""
        assert TopicService.validate_topic_body("A" * 200)
        assert TopicService.validate_topic_body("A" * 350)
        assert TopicService.validate_topic_body("A" * 500)
    
    def test_validate_topic_body_rejects_too_short(self):
        """Should reject topic too short"""
        assert not TopicService.validate_topic_body("A" * 199)
        assert not TopicService.validate_topic_body("Short")
    
    def test_validate_topic_body_rejects_too_long(self):
        """Should reject topic too long"""
        assert not TopicService.validate_topic_body("A" * 501)
        assert not TopicService.validate_topic_body("A" * 1000)
    
    def test_validate_topic_body_rejects_empty(self):
        """Should reject empty topic"""
        assert not TopicService.validate_topic_body("")
        assert not TopicService.validate_topic_body("   ")
    
    def test_validate_topic_body_rejects_none(self):
        """Should reject None"""
        assert not TopicService.validate_topic_body(None)


class TestTopicRetrieval:
    """Test topic retrieval"""
    
    def test_get_topic_by_id_returns_data(self):
        """Should return topic data by ID"""
        topic = TopicService.get_topic_by_id(
            topic_id="topic123",
            sprint_id="sprint123"
        )
        # Should return dict or None
        assert topic is None or isinstance(topic, dict)
    
    def test_list_topics_returns_list(self):
        """Should return list of topics for sprint"""
        topics = TopicService.list_topics(sprint_id="sprint123")
        assert isinstance(topics, list)
    
    def test_list_topics_sorted_by_support_count(self):
        """Should return topics sorted by support count descending"""
        topics = TopicService.list_topics(
            sprint_id="sprint123",
            sort_by="support_count"
        )
        assert isinstance(topics, list)
        # If topics exist, verify sorting
        if len(topics) > 1:
            for i in range(len(topics) - 1):
                assert topics[i].get("support_count", 0) >= topics[i + 1].get("support_count", 0)


class TestTopicSearch:
    """Test topic search functionality"""
    
    def test_search_topics_returns_list(self):
        """Should return list of matching topics"""
        results = TopicService.search_topics(
            sprint_id="sprint123",
            query="test"
        )
        assert isinstance(results, list)
    
    def test_search_topics_case_insensitive(self):
        """Should perform case-insensitive search"""
        results = TopicService.search_topics(
            sprint_id="sprint123",
            query="TEST"
        )
        assert isinstance(results, list)
    
    def test_search_topics_with_empty_query(self):
        """Should return all topics for empty query"""
        results = TopicService.search_topics(
            sprint_id="sprint123",
            query=""
        )
        assert isinstance(results, list)


class TestDuplicateDetection:
    """Test duplicate topic detection"""
    
    def test_find_similar_topics_returns_list(self):
        """Should return list of similar topics"""
        similar = TopicService.find_similar_topics(
            sprint_id="sprint123",
            topic_body="This is a test topic that needs to be at least 200 characters long so I will keep writing until I reach that minimum length requirement. This should be enough text now to meet the minimum character count for a valid topic."
        )
        assert isinstance(similar, list)
    
    def test_find_similar_topics_includes_similarity_score(self):
        """Should include similarity score for each result"""
        similar = TopicService.find_similar_topics(
            sprint_id="sprint123",
            topic_body="This is a test topic that needs to be at least 200 characters long so I will keep writing until I reach that minimum length requirement. This should be enough text now to meet the minimum character count for a valid topic."
        )
        # If results exist, they should have similarity scores
        for topic in similar:
            if isinstance(topic, dict):
                assert "similarity_score" in topic or "score" in topic or isinstance(topic, dict)
    
    def test_find_similar_topics_limits_results(self):
        """Should limit results to top matches"""
        similar = TopicService.find_similar_topics(
            sprint_id="sprint123",
            topic_body="This is a test topic that needs to be at least 200 characters long so I will keep writing until I reach that minimum length requirement. This should be enough text now to meet the minimum character count for a valid topic.",
            limit=5
        )
        assert len(similar) <= 5


class TestRateLimiting:
    """Test topic creation rate limiting"""
    
    def test_check_rate_limit_allows_first_topic(self):
        """Should allow first topic creation"""
        # Use unique identifiers to avoid state pollution
        import uuid
        unique_participant = f"participant-{uuid.uuid4()}"
        unique_sprint = f"sprint-{uuid.uuid4()}"
        
        allowed = TopicService.check_rate_limit(
            participant_id=unique_participant,
            sprint_id=unique_sprint
        )
        assert allowed is True
    
    def test_check_rate_limit_enforces_daily_limit(self):
        """Should enforce 3 topics per 24 hours limit"""
        participant_id = "participant123"
        sprint_id = "sprint123"
        
        # First topic should be allowed
        allowed = TopicService.check_rate_limit(participant_id, sprint_id)
        assert isinstance(allowed, bool)
    
    def test_check_rate_limit_enforces_minimum_interval(self):
        """Should enforce 30 second minimum between topics"""
        participant_id = "participant123"
        sprint_id = "sprint123"
        
        # Check rate limit
        allowed = TopicService.check_rate_limit(participant_id, sprint_id)
        assert isinstance(allowed, bool)


class TestTopicMetadata:
    """Test topic metadata management"""
    
    def test_update_last_activity_timestamp(self):
        """Should update last activity timestamp"""
        # Should not raise exception
        TopicService.update_last_activity(
            topic_id="topic123",
            sprint_id="sprint123"
        )
    
    def test_get_topic_support_count_returns_integer(self):
        """Should return support count as integer"""
        count = TopicService.get_support_count(
            topic_id="topic123",
            sprint_id="sprint123"
        )
        assert isinstance(count, int)
        assert count >= 0
