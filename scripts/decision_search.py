"""
Decision Search System
Finds similar past decisions using keyword matching and decision-type clustering.
"""

import re
from datetime import datetime, timedelta
from decision_memory import DecisionMemory


class DecisionSearch:
    """Searches for similar decisions in memory."""

    # Decision type keywords
    DECISION_TYPE_KEYWORDS = {
        'career': ['job', 'career', 'promotion', 'transition', 'role', 'manager', 'title', 'salary', 'growth', 'opportunity'],
        'technical': ['code', 'tech', 'architecture', 'migration', 'framework', 'tool', 'language', 'system', 'design', 'refactor'],
        'business': ['company', 'strategy', 'product', 'market', 'revenue', 'cost', 'partnership', 'business', 'expansion', 'pivot'],
        'personal': ['family', 'relationship', 'personal', 'life', 'health', 'time', 'hobby', 'education', 'balance', 'wellbeing']
    }

    def __init__(self, memory_dir=None):
        """Initialize search with memory system."""
        self.memory = DecisionMemory(memory_dir)

    def detect_decision_type(self, prompt):
        """
        Detect decision type from prompt using keyword matching.

        Args:
            prompt: User's decision prompt

        Returns:
            decision_type: career|technical|business|personal|mixed
            confidence: 0-100 confidence score
        """
        prompt_lower = prompt.lower()
        type_scores = {}

        # Score each decision type based on keyword frequency
        for dtype, keywords in self.DECISION_TYPE_KEYWORDS.items():
            score = 0
            for keyword in keywords:
                # Count occurrences (case-insensitive)
                count = len(re.findall(r'\b' + keyword + r'\b', prompt_lower))
                score += count * 10

            if score > 0:
                type_scores[dtype] = score

        if not type_scores:
            return 'general', 0

        # Return type with highest score
        best_type = max(type_scores, key=type_scores.get)
        max_score = type_scores[best_type]
        total_score = sum(type_scores.values())
        confidence = min(100, (max_score / total_score) * 100) if total_score > 0 else 50

        return best_type, confidence

    def extract_keywords(self, prompt):
        """
        Extract meaningful keywords from decision prompt.

        Args:
            prompt: User's decision prompt

        Returns:
            keywords: List of extracted keywords
        """
        # Remove common words
        stop_words = {
            'i', 'should', 'should i', 'considering', 'thinking', 'about', 'the', 'a',
            'is', 'are', 'have', 'has', 'do', 'does', 'will', 'would', 'could', 'can',
            'this', 'that', 'what', 'when', 'where', 'why', 'how', 'and', 'or', 'but',
            'my', 'me', 'it', 'its', 'as', 'at', 'by', 'for', 'in', 'on', 'to', 'with'
        }

        # Split into words and filter
        words = re.findall(r'\b\w{4,}\b', prompt.lower())  # Words 4+ chars
        keywords = [w for w in words if w not in stop_words]

        # Remove duplicates, keep order
        seen = set()
        unique_keywords = []
        for k in keywords:
            if k not in seen:
                unique_keywords.append(k)
                seen.add(k)

        return unique_keywords[:10]  # Top 10 keywords

    def search_similar_decisions(self, prompt, limit=3, decision_type=None):
        """
        Search for similar past decisions.

        Args:
            prompt: User's decision prompt
            limit: Max number of similar decisions to return
            decision_type: Override auto-detected type (optional)

        Returns:
            List of similar decisions with relevance scores
        """
        # Reload memory registry to pick up any newly saved decisions
        self.memory._load_registry()

        # Get all decisions from memory
        all_decisions = self.memory.list_decisions()

        if not all_decisions:
            return []

        # Auto-detect decision type if not provided
        if not decision_type:
            decision_type, _ = self.detect_decision_type(prompt)

        # Extract keywords from prompt
        prompt_keywords = set(self.extract_keywords(prompt))

        # Score each decision
        scored_decisions = []

        for decision in all_decisions:
            score = 0
            evidence = []

            # Type match (high weight)
            if decision.get('decision_type') == decision_type:
                score += 40
                evidence.append(f"type:{decision_type}")

            # Keyword match (context + decision context)
            decision_context = (decision.get('context', '') + ' ' + decision.get('decision_type', '')).lower()
            decision_keywords = set(self.extract_keywords(decision_context))
            keyword_overlap = prompt_keywords & decision_keywords

            if keyword_overlap:
                overlap_score = (len(keyword_overlap) / max(len(prompt_keywords), len(decision_keywords))) * 100
                score += overlap_score * 0.4  # 40% weight for keyword match
                evidence.append(f"keywords:{','.join(list(keyword_overlap)[:3])}")

            # Recency boost (recent decisions ranked higher)
            try:
                decision_date = datetime.fromisoformat(decision.get('date', ''))
                days_old = (datetime.now() - decision_date).days
                if days_old < 30:
                    score += 20
                    evidence.append("recent")
                elif days_old < 90:
                    score += 10
            except:
                pass

            if score > 0:
                scored_decisions.append({
                    'id': decision.get('id'),
                    'context': decision.get('context', ''),
                    'type': decision.get('decision_type'),
                    'date': decision.get('date'),
                    'confidence': decision.get('confidence'),
                    'outcome_status': decision.get('outcome_status'),
                    'relevance_score': score,
                    'evidence': evidence
                })

        # Sort by relevance score (highest first)
        scored_decisions.sort(key=lambda x: x['relevance_score'], reverse=True)

        # Return top N
        return scored_decisions[:limit]

    def format_search_results(self, search_results, memory_dir=None):
        """
        Format search results for display.

        Args:
            search_results: List from search_similar_decisions()
            memory_dir: Memory directory (for loading full decisions)

        Returns:
            Formatted string for display
        """
        if not search_results:
            return "[NO RELATED DECISIONS FOUND]"

        memory = DecisionMemory(memory_dir)
        lines = ["[RELATED DECISIONS FOUND]"]

        for i, result in enumerate(search_results, 1):
            date_str = result['date'][:10] if result['date'] else 'Unknown'
            relevance = int(result['relevance_score'])

            # Load full decision to get outcome
            full_decision = memory.load_decision(result['id'])
            outcome_status = result.get('outcome_status', 'pending')

            # Format the result
            lines.append(f"\n#{i} {date_str} [{result['type'].upper()}] (Match: {relevance}%)")
            lines.append(f"   Question: {result['context']}")
            lines.append(f"   Status: {outcome_status}")

            if full_decision and full_decision.get('recommendation'):
                # Extract first line of recommendation
                rec_lines = full_decision['recommendation'].split('\n')
                first_rec = next((l.strip() for l in rec_lines if l.strip()), "")
                if first_rec:
                    lines.append(f"   Recommendation: {first_rec[:100]}...")

            if full_decision and full_decision.get('outcome_notes'):
                lines.append(f"   Outcome: {full_decision['outcome_notes'][:80]}...")

        return "\n".join(lines)

    def get_decision_context_vector(self, prompt):
        """
        Create a context vector for the decision.
        Used for quick similarity without full semantic matching.

        Args:
            prompt: User's decision prompt

        Returns:
            dict with decision context info
        """
        decision_type, type_confidence = self.detect_decision_type(prompt)
        keywords = self.extract_keywords(prompt)

        return {
            'type': decision_type,
            'type_confidence': type_confidence,
            'keywords': keywords,
            'keyword_count': len(keywords),
            'prompt_length': len(prompt)
        }


if __name__ == '__main__':
    # Test the search system
    from decision_memory import DecisionMemory

    # First, create some test decisions
    memory = DecisionMemory()

    test_decisions = [
        {
            'date': '2026-05-31',
            'decision_type': 'career',
            'context': 'Should I transition to management role?',
            'stakes': 'high',
            'recommendation': 'Try management track for 6 months.',
            'confidence': 65
        },
        {
            'date': '2026-06-10',
            'decision_type': 'technical',
            'context': 'Should we migrate from monolith to microservices?',
            'stakes': 'high',
            'recommendation': 'Start with service extraction, not full migration.',
            'confidence': 55
        },
        {
            'date': '2026-06-15',
            'decision_type': 'career',
            'context': 'Accept offer for senior engineer position?',
            'stakes': 'medium',
            'recommendation': 'Yes, with negotiated remote flexibility.',
            'confidence': 80
        }
    ]

    print("Creating test decisions...")
    for test_decision in test_decisions:
        memory.save_decision(test_decision)

    # Test the search
    search = DecisionSearch()

    # Test 1: Career decision search
    print("\n=== Test 1: Career Search ===")
    prompt1 = "I'm thinking about moving into a leadership role. Should I do it?"
    print(f"Query: {prompt1}")
    results1 = search.search_similar_decisions(prompt1)
    print(search.format_search_results(results1))

    # Test 2: Technical decision search
    print("\n=== Test 2: Technical Search ===")
    prompt2 = "Should we refactor our architecture to use microservices?"
    print(f"Query: {prompt2}")
    results2 = search.search_similar_decisions(prompt2)
    print(search.format_search_results(results2))

    # Test 3: Type detection
    print("\n=== Test 3: Type Detection ===")
    test_prompts = [
        "My family wants me to change jobs.",
        "We need to upgrade our tech stack.",
        "Should we expand the company?",
        "Time to learn a new hobby?"
    ]
    for test_prompt in test_prompts:
        dtype, conf = search.detect_decision_type(test_prompt)
        print(f"  '{test_prompt[:30]}...' → {dtype} ({int(conf)}%)")

    # Test 4: Context vector
    print("\n=== Test 4: Context Vector ===")
    vector = search.get_decision_context_vector(prompt1)
    print(f"Context: {vector}")

    print("\n✓ All tests complete")
