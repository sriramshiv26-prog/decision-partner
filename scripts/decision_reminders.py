"""
Decision Outcome Reminder System
Schedules and manages 3-month, 6-month, 12-month outcome follow-ups.
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from decision_memory import DecisionMemory


class DecisionReminder:
    """Manages decision outcome reminders."""

    def __init__(self, memory_dir=None):
        """Initialize reminder system."""
        if memory_dir is None:
            home = Path.home()
            memory_dir = home / ".claude" / "projects" / "-Users-sriram" / "memory" / "decision-partner"

        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.reminders_file = self.memory_dir / "reminders.json"
        self.memory = DecisionMemory(memory_dir)
        self._load_reminders()

    def _load_reminders(self):
        """Load the reminders registry."""
        if self.reminders_file.exists():
            with open(self.reminders_file, 'r') as f:
                self.reminders = json.load(f)
        else:
            self.reminders = {"reminders": []}
            self._save_reminders()

    def _save_reminders(self):
        """Save the reminders registry."""
        with open(self.reminders_file, 'w') as f:
            json.dump(self.reminders, f, indent=2)

    def schedule_reminders(self, decision_id, decision_date_str):
        """
        Schedule outcome reminders for 3m, 6m, 12m.

        Args:
            decision_id: ID of the decision
            decision_date_str: Decision date in ISO format (YYYY-MM-DD)
        """
        try:
            decision_date = datetime.fromisoformat(decision_date_str)
        except:
            decision_date = datetime.now()

        # Calculate reminder dates
        reminder_dates = {
            '3m': decision_date + timedelta(days=90),
            '6m': decision_date + timedelta(days=180),
            '12m': decision_date + timedelta(days=365),
        }

        # Create reminders
        for interval, reminder_date in reminder_dates.items():
            reminder = {
                'id': f"{decision_id}_{interval}",
                'decision_id': decision_id,
                'interval': interval,
                'trigger_date': reminder_date.isoformat()[:10],  # YYYY-MM-DD format
                'status': 'scheduled',
                'created_at': datetime.now().isoformat()
            }

            # Check if reminder already exists
            existing = next(
                (r for r in self.reminders['reminders'] if r['id'] == reminder['id']),
                None
            )

            if not existing:
                self.reminders['reminders'].append(reminder)

        self._save_reminders()

    def get_due_reminders(self, as_of_date=None):
        """
        Get reminders that are due (overdue or today).

        Args:
            as_of_date: Date to check against (defaults to today)

        Returns:
            List of due reminders with decision details
        """
        if as_of_date is None:
            as_of_date = datetime.now().date()
        elif isinstance(as_of_date, str):
            as_of_date = datetime.fromisoformat(as_of_date).date()

        due_reminders = []

        for reminder in self.reminders['reminders']:
            if reminder['status'] != 'scheduled':
                continue

            trigger_date = datetime.fromisoformat(reminder['trigger_date']).date()

            if trigger_date <= as_of_date:
                # Load full decision details
                decision = self.memory.load_decision(reminder['decision_id'])
                reminder['decision'] = decision
                due_reminders.append(reminder)

        # Sort by trigger date (oldest first)
        due_reminders.sort(key=lambda r: r['trigger_date'])

        return due_reminders

    def get_upcoming_reminders(self, days_ahead=30):
        """
        Get reminders scheduled within N days.

        Args:
            days_ahead: Number of days to look ahead

        Returns:
            List of upcoming reminders
        """
        today = datetime.now().date()
        cutoff_date = today + timedelta(days=days_ahead)

        upcoming = []

        for reminder in self.reminders['reminders']:
            if reminder['status'] != 'scheduled':
                continue

            trigger_date = datetime.fromisoformat(reminder['trigger_date']).date()

            if today <= trigger_date <= cutoff_date:
                decision = self.memory.load_decision(reminder['decision_id'])
                reminder['decision'] = decision
                upcoming.append(reminder)

        # Sort by trigger date (soonest first)
        upcoming.sort(key=lambda r: r['trigger_date'])

        return upcoming

    def mark_reminder_completed(self, reminder_id, outcome_data=None):
        """
        Mark a reminder as completed after gathering outcome.

        Args:
            reminder_id: ID of the reminder
            outcome_data: Dict with 'outcome_status' and 'outcome_notes'
        """
        for reminder in self.reminders['reminders']:
            if reminder['id'] == reminder_id:
                reminder['status'] = 'completed'
                reminder['completed_at'] = datetime.now().isoformat()

                # Update decision with outcome if provided
                if outcome_data:
                    decision_id = reminder['decision_id']
                    self.memory.update_outcome(
                        decision_id,
                        outcome_data.get('outcome_status', 'pending'),
                        outcome_data.get('outcome_notes', '')
                    )

                break

        self._save_reminders()

    def format_reminder_prompt(self, reminder):
        """
        Format a reminder for user presentation.

        Args:
            reminder: Reminder dict with decision details

        Returns:
            Formatted string for display
        """
        decision = reminder.get('decision', {})
        interval = reminder['interval']
        trigger_date = reminder['trigger_date']

        prompt_lines = [
            f"\n{'='*60}",
            f"[OUTCOME REMINDER: {interval.upper()} FOLLOW-UP]",
            f"{'='*60}",
            f"\nScheduled for: {trigger_date}",
            f"Original Decision ({decision.get('date', 'Unknown')}): {decision.get('context', 'Unknown')}",
            f"\nOriginal Recommendation:",
            "---"
        ]

        # Add recommendation excerpt
        rec = decision.get('recommendation', 'No recommendation on file')
        rec_lines = rec.split('\n')[:3]  # First 3 lines
        prompt_lines.extend(rec_lines)

        prompt_lines.extend([
            "---",
            f"\nConfidence Level: {decision.get('confidence', 'N/A')}%",
            f"Decision Type: {decision.get('decision_type', 'N/A').upper()}",
            f"Stakes: {decision.get('stakes', 'N/A').upper()}",
            f"\n[FOLLOW-UP QUESTIONS]",
            "1. What was the actual outcome? Did you pursue this decision?",
            "2. How accurate was the original analysis? What changed?",
            "3. What would you do differently now?",
            "4. Has this decision impacted other areas of your life/work?",
            f"\nType: @outcome-response [outcome_status] [notes]",
            f"Example: @outcome-response completed 'Took the role, very happy. Got promoted faster than expected.'",
            f"\n{'='*60}\n"
        ])

        return "\n".join(prompt_lines)

    def get_reminder_statistics(self):
        """Get statistics about reminders."""
        stats = {
            'total_scheduled': 0,
            'total_completed': 0,
            'total_overdue': 0,
            'by_decision_type': {}
        }

        today = datetime.now().date()

        for reminder in self.reminders['reminders']:
            # Count by status
            if reminder['status'] == 'scheduled':
                stats['total_scheduled'] += 1

                # Check if overdue
                trigger_date = datetime.fromisoformat(reminder['trigger_date']).date()
                if trigger_date < today:
                    stats['total_overdue'] += 1

            elif reminder['status'] == 'completed':
                stats['total_completed'] += 1

            # Count by decision type
            decision = self.memory.load_decision(reminder['decision_id'])
            if decision:
                dtype = decision.get('decision_type', 'unknown')
                if dtype not in stats['by_decision_type']:
                    stats['by_decision_type'][dtype] = {'scheduled': 0, 'completed': 0}

                if reminder['status'] == 'scheduled':
                    stats['by_decision_type'][dtype]['scheduled'] += 1
                elif reminder['status'] == 'completed':
                    stats['by_decision_type'][dtype]['completed'] += 1

        return stats


if __name__ == '__main__':
    # Test the reminder system
    reminders = DecisionReminder()

    # Create a test decision and schedule reminders
    test_decision = {
        'date': '2026-05-31',
        'decision_type': 'career',
        'context': 'Should I take the promotion?',
        'stakes': 'high',
        'recommendation': 'Yes, take it. Accelerates growth.',
        'confidence': 75
    }

    decision_id = reminders.memory.save_decision(test_decision)
    print(f"✓ Created test decision: {decision_id}")

    # Schedule reminders
    reminders.schedule_reminders(decision_id, '2026-05-31')
    print(f"✓ Scheduled reminders for {decision_id}")

    # Get upcoming reminders (within 400 days)
    upcoming = reminders.get_upcoming_reminders(400)
    print(f"✓ {len(upcoming)} upcoming reminders scheduled")

    # Format a reminder
    if upcoming:
        formatted = reminders.format_reminder_prompt(upcoming[0])
        print("\n✓ Sample formatted reminder:")
        print(formatted)

    # Get statistics
    stats = reminders.get_reminder_statistics()
    print(f"✓ Reminder statistics: {stats}")
