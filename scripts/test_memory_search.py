"""
Comprehensive test suite for decision memory and search systems.
"""

import os
import tempfile
from pathlib import Path
from decision_memory import DecisionMemory
from decision_search import DecisionSearch


def test_memory_save_load():
    """Test saving and loading decisions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)

        test_data = {
            'date': '2026-05-31',
            'decision_type': 'career',
            'context': 'Should I take the promotion?',
            'stakes': 'high',
            'triage': 'High-stakes, irreversible decision, 1-week deadline.',
            'recommendation': 'Yes, take it. Growth opportunity.',
            'confidence': 75
        }

        # Save
        decision_id = memory.save_decision(test_data)
        assert decision_id is not None
        assert decision_id.startswith('decision_')

        # Load
        loaded = memory.load_decision(decision_id)
        assert loaded is not None
        assert loaded['context'] == test_data['context']
        assert loaded['confidence'] == '75'

        print("✓ Test: Memory save/load")


def test_memory_list():
    """Test listing decisions with filtering."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)

        # Save multiple decisions
        career_decision = {
            'date': '2026-05-31',
            'decision_type': 'career',
            'context': 'Career question',
            'stakes': 'high',
        }
        tech_decision = {
            'date': '2026-06-01',
            'decision_type': 'technical',
            'context': 'Technical question',
            'stakes': 'medium',
        }

        memory.save_decision(career_decision)
        memory.save_decision(tech_decision)

        # List all
        all_decisions = memory.list_decisions()
        assert len(all_decisions) == 2

        # Filter by type
        career_decisions = memory.list_decisions(decision_type='career')
        assert len(career_decisions) == 1
        assert career_decisions[0]['decision_type'] == 'career'

        print("✓ Test: Memory list and filtering")


def test_memory_statistics():
    """Test decision statistics generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)

        decisions = [
            {'date': '2026-05-31', 'decision_type': 'career', 'context': 'Q1', 'confidence': 60},
            {'date': '2026-06-01', 'decision_type': 'career', 'context': 'Q2', 'confidence': 70},
            {'date': '2026-06-02', 'decision_type': 'technical', 'context': 'Q3', 'confidence': 80},
        ]

        for decision in decisions:
            memory.save_decision(decision)

        stats = memory.get_statistics()

        assert stats['total_decisions'] == 3
        assert stats['by_type']['career'] == 2
        assert stats['by_type']['technical'] == 1
        assert abs(stats['average_confidence'] - 70) < 1  # Average of 60, 70, 80

        print("✓ Test: Memory statistics")


def test_search_type_detection():
    """Test decision type detection."""
    search = DecisionSearch()

    # Career
    dtype, conf = search.detect_decision_type("Should I take the management role?")
    assert dtype == 'career'
    assert conf > 50

    # Technical
    dtype, conf = search.detect_decision_type("Should we migrate to microservices architecture?")
    assert dtype == 'technical'
    assert conf > 50

    # Business
    dtype, conf = search.detect_decision_type("Should we pivot the business strategy?")
    assert dtype == 'business'
    assert conf > 50

    # Personal
    dtype, conf = search.detect_decision_type("Should I spend more time with family?")
    assert dtype == 'personal'
    assert conf > 50

    print("✓ Test: Type detection")


def test_search_keyword_extraction():
    """Test keyword extraction."""
    search = DecisionSearch()

    keywords = search.extract_keywords("Should I take the senior engineer role at Google?")

    # Should extract meaningful keywords
    assert len(keywords) > 0
    assert any(k in ['senior', 'engineer', 'role', 'google'] for k in keywords)

    # Should exclude stop words
    assert 'i' not in keywords
    assert 'the' not in keywords

    print("✓ Test: Keyword extraction")


def test_search_similar_decisions():
    """Test finding similar decisions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)
        search = DecisionSearch(tmpdir)

        # Create test decisions
        decisions = [
            {
                'date': '2026-05-31',
                'decision_type': 'career',
                'context': 'Should I take the management role?',
                'stakes': 'high',
            },
            {
                'date': '2026-06-01',
                'decision_type': 'career',
                'context': 'Should I accept the senior engineer position?',
                'stakes': 'medium',
            },
            {
                'date': '2026-06-02',
                'decision_type': 'technical',
                'context': 'Should we migrate to microservices?',
                'stakes': 'high',
            }
        ]

        for decision in decisions:
            memory.save_decision(decision)

        # Search for similar career decision
        results = search.search_similar_decisions(
            "I'm considering a promotion to senior role",
            limit=2
        )

        assert len(results) == 2
        # First result should be career type
        assert results[0]['type'] == 'career'

        print("✓ Test: Similar decision search")


def test_search_format_results():
    """Test formatting search results for display."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)
        search = DecisionSearch(tmpdir)

        # Create a decision
        decision = {
            'date': '2026-05-31',
            'decision_type': 'career',
            'context': 'Should I take the promotion?',
            'stakes': 'high',
            'recommendation': 'Yes, growth opportunity.',
        }
        decision_id = memory.save_decision(decision)

        # Search
        results = search.search_similar_decisions("Should I take the new role?")

        # Format
        formatted = search.format_search_results(results, tmpdir)

        assert '[RELATED DECISIONS FOUND]' in formatted
        assert 'CAREER' in formatted
        assert 'promotion' in formatted or 'Should I take the promotion?' in formatted

        print("✓ Test: Result formatting")


def test_memory_update_outcome():
    """Test updating decision outcomes."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)

        # Save decision
        decision = {
            'date': '2026-05-31',
            'decision_type': 'career',
            'context': 'Should I take the role?',
            'stakes': 'high',
        }
        decision_id = memory.save_decision(decision)

        # Update outcome
        memory.update_outcome(decision_id, 'completed', 'Took role, very happy.')

        # Verify update
        updated = memory.load_decision(decision_id)
        assert updated['outcome_status'] == 'completed'
        assert 'very happy' in updated.get('outcome_notes', '')

        # Verify in registry
        decisions = memory.list_decisions()
        found = next((d for d in decisions if d['id'] == decision_id), None)
        assert found is not None
        assert found['outcome_status'] == 'completed'

        print("✓ Test: Outcome update")


def test_integration_memory_to_search():
    """Test full integration from memory to search."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = DecisionMemory(tmpdir)
        search = DecisionSearch(tmpdir)

        # Save 5 test decisions
        test_decisions = [
            {
                'date': '2026-05-01',
                'decision_type': 'career',
                'context': 'Should I transition to management?',
                'stakes': 'high',
                'recommendation': 'Try management for 6 months.',
                'confidence': 65,
            },
            {
                'date': '2026-05-15',
                'decision_type': 'career',
                'context': 'Accept senior engineer position?',
                'stakes': 'medium',
                'recommendation': 'Yes, with negotiated terms.',
                'confidence': 80,
            },
            {
                'date': '2026-06-01',
                'decision_type': 'technical',
                'context': 'Migrate to microservices?',
                'stakes': 'high',
                'recommendation': 'Start with extraction pattern.',
                'confidence': 55,
            },
            {
                'date': '2026-06-10',
                'decision_type': 'business',
                'context': 'Expand to new market?',
                'stakes': 'high',
                'recommendation': 'Validate with 3-month pilot.',
                'confidence': 50,
            },
            {
                'date': '2026-06-15',
                'decision_type': 'personal',
                'context': 'Should I prioritize family time?',
                'stakes': 'medium',
                'recommendation': 'Set boundaries.',
                'confidence': 75,
            }
        ]

        for decision in test_decisions:
            memory.save_decision(decision)

        # Query for career decisions
        results = search.search_similar_decisions(
            "I'm thinking about moving into a leadership role",
            limit=3
        )

        assert len(results) > 0
        # Results should be sorted by relevance
        assert results[0]['type'] == 'career'

        # Get statistics
        stats = memory.get_statistics()
        assert stats['total_decisions'] == 5
        assert len(stats['by_type']) == 4  # 4 unique types (career, technical, business, personal)

        print("✓ Test: Full integration (memory → search → results)")


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 50)
    print("PHASE 2A TEST SUITE: Memory & Search")
    print("=" * 50 + "\n")

    tests = [
        test_memory_save_load,
        test_memory_list,
        test_memory_statistics,
        test_search_type_detection,
        test_search_keyword_extraction,
        test_search_similar_decisions,
        test_search_format_results,
        test_memory_update_outcome,
        test_integration_memory_to_search,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ Test failed: {test.__name__}")
            print(f"  Error: {str(e)}")
            failed += 1

    print("\n" + "=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50 + "\n")

    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)
