"""
Decision Memory Storage System
Stores and manages decision records with full metadata and outcomes.
"""

import os
import json
from datetime import datetime
from pathlib import Path
import uuid
import re


class DecisionMemory:
    """Manages decision storage and retrieval."""

    def __init__(self, memory_dir=None):
        """
        Initialize memory system.

        Args:
            memory_dir: Base directory for decision storage
                       Defaults to ~/.claude/projects/.../memory/decision-partner/
        """
        if memory_dir is None:
            home = Path.home()
            memory_dir = (home / ".claude" / "projects" / "-Users-sriram" / "memory" / "decision-partner")

        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.registry_file = self.memory_dir / "registry.json"
        self._load_registry()

    def _load_registry(self):
        """Load the decision registry (index of all decisions)."""
        if self.registry_file.exists():
            with open(self.registry_file, 'r') as f:
                self.registry = json.load(f)
        else:
            self.registry = {"decisions": []}
            self._save_registry()

    def _save_registry(self):
        """Save the decision registry."""
        with open(self.registry_file, 'w') as f:
            json.dump(self.registry, f, indent=2)

    def generate_decision_id(self):
        """
        Generate a unique decision ID.
        Format: decision_YYYY_MM_DD_HH_MM_SS_TYPE
        """
        now = datetime.now()
        timestamp = now.strftime("%Y_%m_%d_%H_%M_%S")
        unique_suffix = str(uuid.uuid4())[:8]
        return f"decision_{timestamp}_{unique_suffix}"

    def save_decision(self, decision_data):
        """
        Save a decision record to memory.

        Args:
            decision_data: Dict with keys:
                - id: (optional) decision ID, generated if not provided
                - date: decision date (ISO format)
                - decision_type: career|technical|business|personal
                - context: brief description
                - stakes: high|medium|low
                - reversibility: high|medium|low
                - triage: triage analysis text
                - criteria: criteria analysis text
                - swot: SWOT analysis text
                - bias_analysis: bias check text
                - recommendation: recommendation text
                - confidence: confidence percentage (0-100)

        Returns:
            decision_id: ID of saved decision
        """
        if 'id' not in decision_data or not decision_data['id']:
            decision_data['id'] = self.generate_decision_id()

        decision_id = decision_data['id']

        # Ensure required fields
        decision_data.setdefault('date', datetime.now().isoformat())
        decision_data.setdefault('decision_type', 'general')
        decision_data.setdefault('stakes', 'medium')
        decision_data.setdefault('reversibility', 'medium')
        decision_data.setdefault('confidence', 0)
        decision_data.setdefault('outcome_status', 'pending')

        # Create markdown file
        markdown_content = self._serialize_decision(decision_data)
        decision_file = self.memory_dir / f"{decision_id}.md"

        with open(decision_file, 'w') as f:
            f.write(markdown_content)

        # Update registry
        registry_entry = {
            'id': decision_id,
            'date': decision_data['date'],
            'decision_type': decision_data['decision_type'],
            'context': decision_data.get('context', ''),
            'stakes': decision_data['stakes'],
            'confidence': decision_data.get('confidence', 0),
            'outcome_status': decision_data.get('outcome_status', 'pending')
        }

        # Remove old entry if exists
        self.registry['decisions'] = [d for d in self.registry['decisions'] if d['id'] != decision_id]
        self.registry['decisions'].append(registry_entry)
        self._save_registry()

        return decision_id

    def load_decision(self, decision_id):
        """
        Load a decision record from memory.

        Args:
            decision_id: ID of decision to load

        Returns:
            decision_data: Dict with decision content and metadata
        """
        decision_file = self.memory_dir / f"{decision_id}.md"

        if not decision_file.exists():
            return None

        with open(decision_file, 'r') as f:
            content = f.read()

        return self._parse_decision(content, decision_id)

    def _serialize_decision(self, decision_data):
        """Convert decision dict to markdown with YAML frontmatter."""
        lines = ['---']

        # Metadata fields for frontmatter
        metadata_fields = ['id', 'date', 'decision_type', 'context', 'stakes', 'reversibility', 'confidence', 'outcome_status']
        for field in metadata_fields:
            if field in decision_data:
                value = decision_data[field]
                if isinstance(value, str):
                    lines.append(f"{field}: {value}")
                else:
                    lines.append(f"{field}: {json.dumps(value)}")

        lines.append('---\n')

        # Content sections
        if 'triage' in decision_data:
            lines.append('## Triage')
            lines.append(decision_data['triage'])
            lines.append('')

        if 'criteria' in decision_data:
            lines.append('## Criteria')
            lines.append(decision_data['criteria'])
            lines.append('')

        if 'swot' in decision_data:
            lines.append('## SWOT Analysis')
            lines.append(decision_data['swot'])
            lines.append('')

        if 'bias_analysis' in decision_data:
            lines.append('## Bias & Risk Analysis')
            lines.append(decision_data['bias_analysis'])
            lines.append('')

        if 'recommendation' in decision_data:
            lines.append('## Recommendation')
            lines.append(decision_data['recommendation'])
            lines.append('')

        # Outcome tracking section
        lines.append('## Outcome Tracking')
        outcome_status = decision_data.get('outcome_status', 'pending')
        lines.append(f'- Status: {outcome_status}')

        if 'outcome_notes' in decision_data:
            lines.append(f'- Notes: {decision_data["outcome_notes"]}')

        lines.append('- 3-month follow-up: [not yet scheduled]')
        lines.append('- 6-month follow-up: [not yet scheduled]')
        lines.append('- 12-month follow-up: [not yet scheduled]')
        lines.append('')

        return '\n'.join(lines)

    def _parse_decision(self, content, decision_id):
        """Parse markdown with YAML frontmatter into decision dict."""
        parts = content.split('---')
        if len(parts) < 3:
            return None

        # Parse frontmatter
        frontmatter = parts[1].strip()
        body = '---'.join(parts[2:]).strip()

        metadata = {}
        for line in frontmatter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                metadata[key] = value

        # Parse body sections
        decision_data = metadata.copy()
        decision_data['id'] = decision_id

        # Extract sections
        sections = {
            'triage': 'Triage',
            'criteria': 'Criteria',
            'swot': 'SWOT Analysis',
            'bias_analysis': 'Bias & Risk Analysis',
            'recommendation': 'Recommendation'
        }

        for key, section_name in sections.items():
            match = re.search(f'## {section_name}\n(.*?)(?=##|$)', body, re.DOTALL)
            if match:
                decision_data[key] = match.group(1).strip()

        # Extract outcome tracking
        outcome_match = re.search(r'## Outcome Tracking\n(.*?)(?=##|$)', body, re.DOTALL)
        if outcome_match:
            outcome_text = outcome_match.group(1)
            # Parse status
            status_match = re.search(r'Status:\s*(\S+)', outcome_text)
            if status_match:
                decision_data['outcome_status'] = status_match.group(1)
            # Parse notes
            notes_match = re.search(r'Notes:\s*(.+?)(?:\n|$)', outcome_text)
            if notes_match:
                decision_data['outcome_notes'] = notes_match.group(1).strip()

        return decision_data

    def list_decisions(self, decision_type=None, status=None, limit=None):
        """
        List decisions with optional filtering.

        Args:
            decision_type: Filter by type (career|technical|business|personal)
            status: Filter by status (pending|completed|regretted)
            limit: Max number of results

        Returns:
            List of decisions (sorted by date, newest first)
        """
        decisions = self.registry['decisions'].copy()

        # Filter by type
        if decision_type:
            decisions = [d for d in decisions if d['decision_type'] == decision_type]

        # Filter by status
        if status:
            decisions = [d for d in decisions if d['outcome_status'] == status]

        # Sort by date (newest first)
        decisions.sort(key=lambda d: d['date'], reverse=True)

        # Apply limit
        if limit:
            decisions = decisions[:limit]

        return decisions

    def update_outcome(self, decision_id, outcome_status, outcome_notes=None):
        """
        Update decision outcome status.

        Args:
            decision_id: ID of decision
            outcome_status: completed|regretted|pending|partial
            outcome_notes: Optional notes about outcome
        """
        # Update registry
        for decision in self.registry['decisions']:
            if decision['id'] == decision_id:
                decision['outcome_status'] = outcome_status
                break
        self._save_registry()

        # Update decision file
        decision = self.load_decision(decision_id)
        if decision:
            decision['outcome_status'] = outcome_status
            if outcome_notes:
                decision['outcome_notes'] = outcome_notes

            markdown = self._serialize_decision(decision)
            decision_file = self.memory_dir / f"{decision_id}.md"
            with open(decision_file, 'w') as f:
                f.write(markdown)

    def get_statistics(self):
        """Get decision statistics."""
        decisions = self.registry['decisions']

        stats = {
            'total_decisions': len(decisions),
            'by_type': {},
            'by_status': {},
            'average_confidence': 0
        }

        total_confidence = 0
        confidence_count = 0

        for decision in decisions:
            # By type
            dtype = decision.get('decision_type', 'general')
            if dtype not in stats['by_type']:
                stats['by_type'][dtype] = 0
            stats['by_type'][dtype] += 1

            # By status
            status = decision.get('outcome_status', 'pending')
            if status not in stats['by_status']:
                stats['by_status'][status] = 0
            stats['by_status'][status] += 1

            # Confidence average
            try:
                conf = int(decision.get('confidence', 0))
                total_confidence += conf
                confidence_count += 1
            except:
                pass

        if confidence_count > 0:
            stats['average_confidence'] = total_confidence / confidence_count

        return stats


if __name__ == '__main__':
    # Test the memory system
    memory = DecisionMemory()

    # Test save
    test_decision = {
        'date': '2026-05-31',
        'decision_type': 'career',
        'context': 'Should I transition to management?',
        'stakes': 'high',
        'reversibility': 'medium',
        'triage': 'High-stakes, medium reversibility, 6-month timeline.',
        'criteria': 'Career growth (40%), team impact (30%), technical skills (20%), work-life balance (10%)',
        'swot': 'Strengths: leadership interest, team management skills. Weaknesses: less hands-on coding.',
        'bias_analysis': 'Status quo bias likely. Consider grass-is-greener effect.',
        'recommendation': 'Try 6-month trial in management-adjacent role.',
        'confidence': 65
    }

    decision_id = memory.save_decision(test_decision)
    print(f"✓ Saved decision: {decision_id}")

    # Test load
    loaded = memory.load_decision(decision_id)
    print(f"✓ Loaded decision: {loaded['context']}")

    # Test list
    decisions = memory.list_decisions()
    print(f"✓ Total decisions in memory: {len(decisions)}")

    # Test statistics
    stats = memory.get_statistics()
    print(f"✓ Statistics: {stats}")
