"""
Decision Pattern Detection & Learning System
Identifies recurring decision patterns and success rates by decision type.
"""

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from decision_memory import DecisionMemory


class DecisionPatterns:
    """Detects patterns in decision history and learning."""

    def __init__(self, memory_dir=None):
        """Initialize pattern detection system."""
        if memory_dir is None:
            home = Path.home()
            memory_dir = home / ".claude" / "projects" / "-Users-sriram" / "memory" / "decision-partner"

        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.patterns_file = self.memory_dir / "patterns.json"
        self.memory = DecisionMemory(memory_dir)
        self._load_patterns()

    def _load_patterns(self):
        """Load the patterns cache."""
        if self.patterns_file.exists():
            with open(self.patterns_file, 'r') as f:
                self.patterns = json.load(f)
        else:
            self.patterns = {
                'last_updated': None,
                'statistics': {},
                'bias_patterns': {},
                'confidence_calibration': {}
            }
            self._save_patterns()

    def _save_patterns(self):
        """Save the patterns cache."""
        self.patterns['last_updated'] = datetime.now().isoformat()
        with open(self.patterns_file, 'w') as f:
            json.dump(self.patterns, f, indent=2)

    def analyze_all_decisions(self):
        """
        Analyze all decisions to detect patterns.
        Run after significant decisions added.
        """
        decisions = self.memory.list_decisions()

        if len(decisions) < 2:
            return {"message": "Insufficient decisions (need >= 2 for pattern analysis)"}

        # 1. Decision statistics
        stats = self._calculate_statistics(decisions)

        # 2. Bias frequency analysis
        bias_patterns = self._analyze_bias_patterns(decisions)

        # 3. Confidence calibration
        confidence_calibration = self._analyze_confidence_calibration(decisions)

        # 4. Success factors
        success_factors = self._analyze_success_factors(decisions)

        # Store results
        self.patterns['statistics'] = stats
        self.patterns['bias_patterns'] = bias_patterns
        self.patterns['confidence_calibration'] = confidence_calibration
        self.patterns['success_factors'] = success_factors
        self._save_patterns()

        return {
            'decisions_analyzed': len(decisions),
            'statistics': stats,
            'bias_patterns': bias_patterns,
            'success_factors': success_factors
        }

    def _calculate_statistics(self, decisions):
        """Calculate basic decision statistics."""
        stats = {
            'total_decisions': len(decisions),
            'by_type': defaultdict(lambda: {'count': 0, 'success_count': 0, 'avg_confidence': 0}),
            'by_stakes': defaultdict(lambda: {'count': 0, 'success_count': 0}),
            'average_confidence_overall': 0,
            'decision_velocity': {}  # decisions per month
        }

        confidence_values = []
        decisions_by_month = defaultdict(int)

        for decision in decisions:
            dtype = decision.get('decision_type', 'unknown')
            stakes = decision.get('stakes', 'unknown')
            confidence = int(decision.get('confidence', 0)) if decision.get('confidence') else 0

            # By type
            stats['by_type'][dtype]['count'] += 1
            if decision.get('outcome_status') == 'completed':
                stats['by_type'][dtype]['success_count'] += 1

            # By stakes
            stats['by_stakes'][stakes]['count'] += 1
            if decision.get('outcome_status') == 'completed':
                stats['by_stakes'][stakes]['success_count'] += 1

            # Confidence tracking
            if confidence > 0:
                confidence_values.append(confidence)

            # Decision velocity
            try:
                date = decision.get('date', '')[:7]  # YYYY-MM
                decisions_by_month[date] += 1
            except:
                pass

        # Calculate averages
        if confidence_values:
            stats['average_confidence_overall'] = sum(confidence_values) / len(confidence_values)

        # Convert defaultdicts to regular dicts
        stats['by_type'] = {k: dict(v) for k, v in stats['by_type'].items()}
        stats['by_stakes'] = {k: dict(v) for k, v in stats['by_stakes'].items()}
        stats['decision_velocity'] = dict(decisions_by_month)

        # Calculate success rates
        for dtype in stats['by_type']:
            count = stats['by_type'][dtype]['count']
            success = stats['by_type'][dtype]['success_count']
            if count > 0:
                stats['by_type'][dtype]['success_rate'] = (success / count) * 100
                stats['by_type'][dtype]['pending'] = count - success

        return dict(stats)

    def _analyze_bias_patterns(self, decisions):
        """Identify recurring bias patterns."""
        bias_patterns = defaultdict(lambda: {'frequency': 0, 'examples': []})

        for decision in decisions:
            bias_analysis = decision.get('bias_analysis', '')

            # Extract mentioned biases
            biases = [
                ('optimism', 'optimism'),
                ('status quo', 'status_quo'),
                ('sunk cost', 'sunk_cost'),
                ('confirmation', 'confirmation'),
                ('availability', 'availability'),
                ('grass-is-green', 'grass_is_green'),
                ('urgency', 'urgency'),
                ('false dichotomy', 'false_dichotomy'),
                ('false choice', 'false_choice')
            ]

            for bias_name, bias_key in biases:
                if bias_name.lower() in bias_analysis.lower():
                    bias_patterns[bias_key]['frequency'] += 1
                    if len(bias_patterns[bias_key]['examples']) < 2:
                        bias_patterns[bias_key]['examples'].append(
                            f"{decision.get('decision_type', 'unknown').upper()}: {decision.get('context', '')[:50]}"
                        )

        # Filter to only detected biases
        detected_biases = {k: dict(v) for k, v in bias_patterns.items() if v['frequency'] > 0}

        # Sort by frequency
        sorted_biases = dict(sorted(
            detected_biases.items(),
            key=lambda x: x[1]['frequency'],
            reverse=True
        ))

        return sorted_biases

    def _analyze_confidence_calibration(self, decisions):
        """Analyze if confidence levels match actual outcomes."""
        calibration = {
            'high_confidence': {'count': 0, 'success_count': 0, 'success_rate': 0},
            'medium_confidence': {'count': 0, 'success_count': 0, 'success_rate': 0},
            'low_confidence': {'count': 0, 'success_count': 0, 'success_rate': 0},
            'overall_accuracy': 0
        }

        completed_decisions = [d for d in decisions if d.get('outcome_status') == 'completed']

        if not completed_decisions:
            return calibration

        for decision in completed_decisions:
            confidence = int(decision.get('confidence', 0)) if decision.get('confidence') else 0

            if confidence >= 70:
                bucket = 'high_confidence'
            elif confidence >= 50:
                bucket = 'medium_confidence'
            else:
                bucket = 'low_confidence'

            calibration[bucket]['count'] += 1
            # Assume "completed" status means success (for MVP)
            if decision.get('outcome_status') == 'completed':
                calibration[bucket]['success_count'] += 1

        # Calculate success rates
        for bucket in ['high_confidence', 'medium_confidence', 'low_confidence']:
            if calibration[bucket]['count'] > 0:
                calibration[bucket]['success_rate'] = (
                    calibration[bucket]['success_count'] / calibration[bucket]['count']
                ) * 100

        # Overall accuracy
        total = sum(d['count'] for d in calibration.values() if isinstance(d, dict))
        total_success = sum(d['success_count'] for d in calibration.values() if isinstance(d, dict))
        if total > 0:
            calibration['overall_accuracy'] = (total_success / total) * 100

        return calibration

    def _analyze_success_factors(self, decisions):
        """Identify factors that correlate with success."""
        completed_decisions = [d for d in decisions if d.get('outcome_status') == 'completed']

        if not completed_decisions:
            return {}

        success_factors = {}

        # By stakes
        stakes_success = defaultdict(lambda: {'count': 0, 'success': 0})
        for decision in completed_decisions:
            stakes = decision.get('stakes', 'unknown')
            stakes_success[stakes]['count'] += 1
            stakes_success[stakes]['success'] += 1

        # By reversibility
        reversibility_success = defaultdict(lambda: {'count': 0, 'success': 0})
        for decision in completed_decisions:
            rev = decision.get('reversibility', 'unknown')
            reversibility_success[rev]['count'] += 1
            reversibility_success[rev]['success'] += 1

        success_factors['by_stakes'] = dict(stakes_success)
        success_factors['by_reversibility'] = dict(reversibility_success)

        return success_factors

    def get_pattern_insights(self):
        """Get actionable insights from patterns."""
        if not self.patterns.get('statistics'):
            return {"message": "No patterns available yet"}

        insights = []

        # Insight 1: Most common bias
        biases = self.patterns.get('bias_patterns', {})
        if biases:
            most_common_bias = max(biases.items(), key=lambda x: x[1]['frequency'])
            bias_name = most_common_bias[0].replace('_', ' ').title()
            bias_freq = most_common_bias[1]['frequency']
            insights.append(
                f"🔍 Your most common bias: {bias_name} ({bias_freq}x identified). "
                f"When deciding: check for '{bias_name.lower()}' first."
            )

        # Insight 2: Confidence calibration
        calibration = self.patterns.get('confidence_calibration', {})
        if calibration and calibration.get('high_confidence', {}).get('success_rate'):
            high_success = calibration['high_confidence']['success_rate']
            calibration_msg = "You are well-calibrated." if 65 <= high_success <= 75 else "Adjust confidence levels accordingly."
            insights.append(
                f"📊 Confidence calibration: Your 70%+ confidence decisions succeed {high_success:.0f}% of the time. {calibration_msg}"
            )

        # Insight 3: Decision type performance
        stats = self.patterns.get('statistics', {})
        if stats.get('by_type'):
            best_type = max(
                stats['by_type'].items(),
                key=lambda x: x[1].get('success_rate', 0)
            )
            insights.append(
                f"⭐ Best performing: {best_type[0].upper()} decisions ({best_type[1].get('success_rate', 0):.0f}% success). "
                f"Consider applying that framework to other decision types."
            )

        # Insight 4: Recommendation
        if len(self.patterns.get('statistics', {}).get('by_type', {})) < 3:
            insights.append(
                "💡 Collect more data: You need decisions across multiple types to identify full patterns."
            )

        return {"insights": insights}

    def format_pattern_report(self):
        """Format patterns as a readable report."""
        if not self.patterns.get('statistics'):
            return "[NO PATTERNS AVAILABLE YET - Need 2+ decisions]\n"

        lines = [
            "\n" + "=" * 60,
            "[DECISION PATTERNS - LEARNINGS]",
            "=" * 60 + "\n"
        ]

        # Statistics
        stats = self.patterns['statistics']
        lines.append(f"Total Decisions: {stats['total_decisions']}")

        if stats.get('by_type'):
            lines.append("\nDecisions by Type:")
            for dtype, data in stats['by_type'].items():
                success_rate = data.get('success_rate', 0)
                count = data['count']
                success = data['success_count']
                pending = data.get('pending', count - success)
                lines.append(
                    f"  • {dtype.upper()}: {count} total "
                    f"({success} completed, {pending} pending) "
                    f"- {success_rate:.0f}% success"
                )

        # Biases
        biases = self.patterns.get('bias_patterns', {})
        if biases:
            lines.append("\nMost Common Biases:")
            for bias_name, data in list(biases.items())[:3]:
                lines.append(f"  • {bias_name.replace('_', ' ').title()}: {data['frequency']}x")

        # Confidence
        calib = self.patterns.get('confidence_calibration', {})
        if calib:
            lines.append(f"\nConfidence Accuracy:")
            if calib.get('high_confidence', {}).get('count'):
                lines.append(
                    f"  • 70%+ confidence: {calib['high_confidence']['success_rate']:.0f}% actual success"
                )
            if calib.get('medium_confidence', {}).get('count'):
                lines.append(
                    f"  • 50-70% confidence: {calib['medium_confidence']['success_rate']:.0f}% actual success"
                )

        # Insights
        insights = self.get_pattern_insights()
        if insights.get('insights'):
            lines.append("\n[KEY INSIGHTS]")
            for insight in insights['insights']:
                lines.append(f"  {insight}")

        lines.append("\n" + "=" * 60 + "\n")

        return "\n".join(lines)


if __name__ == '__main__':
    # Test the pattern system
    patterns = DecisionPatterns()

    # Create test decisions with various attributes
    test_decisions = [
        {
            'date': '2026-05-01',
            'decision_type': 'career',
            'context': 'Take management role?',
            'stakes': 'high',
            'reversibility': 'medium',
            'confidence': 65,
            'outcome_status': 'completed',
            'bias_analysis': 'Status quo bias identified'
        },
        {
            'date': '2026-05-15',
            'decision_type': 'career',
            'context': 'Accept senior engineer position?',
            'stakes': 'medium',
            'reversibility': 'high',
            'confidence': 80,
            'outcome_status': 'completed',
            'bias_analysis': 'Optimism bias about growth'
        },
        {
            'date': '2026-06-01',
            'decision_type': 'technical',
            'context': 'Migrate to microservices?',
            'stakes': 'high',
            'reversibility': 'low',
            'confidence': 55,
            'outcome_status': 'pending',
            'bias_analysis': 'Confirmation bias on architecture'
        },
    ]

    print("Creating test decisions...")
    for test in test_decisions:
        patterns.memory.save_decision(test)

    print("✓ Saved 3 test decisions")

    # Analyze patterns
    print("\nAnalyzing patterns...")
    analysis = patterns.analyze_all_decisions()
    print(f"✓ Analyzed {analysis['decisions_analyzed']} decisions")

    # Get insights
    print("\nExtracting insights...")
    insights = patterns.get_pattern_insights()
    print(f"✓ Generated {len(insights.get('insights', []))} insights")

    # Format report
    print("\n✓ Pattern Report:\n")
    print(patterns.format_pattern_report())
