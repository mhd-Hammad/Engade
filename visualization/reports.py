"""Report generation module — creates matplotlib graphs and summary from session CSV."""

import os

import matplotlib.pyplot as plt
import pandas as pd


class ReportGenerator:
    """Generates end-of-session graphs and summary statistics from CSV data."""

    def __init__(self, csv_path):
        """
        Load session CSV data.

        Args:
            csv_path: Path to the session CSV file.
        """
        self._csv_path = csv_path
        self._df = pd.read_csv(csv_path)
        self._df["timestamp"] = pd.to_datetime(self._df["timestamp"])

        # Calculate minutes elapsed for x-axis
        start_time = self._df["timestamp"].iloc[0]
        self._df["minutes"] = (self._df["timestamp"] - start_time).dt.total_seconds() / 60

        # Output directory (same folder as CSV)
        self._output_dir = os.path.dirname(csv_path)

    def generate_all(self):
        """Generate all 4 graphs and print summary."""
        self._graph_engagement_timeline()
        self._graph_state_distribution()
        self._graph_interval_breakdown()
        self._graph_fatigue_indicator()

        self._print_summary()

        plt.show()

    def _graph_engagement_timeline(self):
        """Graph 1: Engagement score over time (line chart)."""
        fig, ax = plt.subplots(figsize=(10, 4))

        ax.plot(self._df["minutes"], self._df["engagement_score"],
                color="#2E86AB", linewidth=2)

        # Color zones
        ax.axhspan(70, 100, alpha=0.1, color="green", label="Good (>70%)")
        ax.axhspan(0, 40, alpha=0.1, color="red", label="Low (<40%)")

        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Engagement (%)")
        ax.set_title("Engagement Over Time")
        ax.set_ylim(0, 100)
        ax.legend(loc="lower left")
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return

    def _graph_state_distribution(self):
        """Graph 2: Overall state distribution (pie chart)."""
        # Sum all state columns
        state_cols = [
            "attentive", "highly_engaged", "briefly_distracted",
            "distracted", "looking_down_notes", "looking_down_extended",
            "drowsy", "yawning"
        ]

        totals = {}
        for col in state_cols:
            if col in self._df.columns:
                totals[col] = self._df[col].sum()

        # Remove zero values
        totals = {k: v for k, v in totals.items() if v > 0}

        if not totals:
            return None

        # Colors matching overlay
        colors_map = {
            "attentive": "#28A745",
            "highly_engaged": "#1B7A34",
            "briefly_distracted": "#FD7E14",
            "distracted": "#DC3545",
            "looking_down_notes": "#FFC107",
            "looking_down_extended": "#E83E8C",
            "drowsy": "#6F42C1",
            "yawning": "#6C757D",
        }

        labels = [k.replace("_", " ").title() for k in totals.keys()]
        values = list(totals.values())
        colors = [colors_map.get(k, "#999999") for k in totals.keys()]

        fig, ax = plt.subplots(figsize=(7, 7))
        ax.pie(values, labels=labels, colors=colors, autopct="%1.1f%%",
               startangle=90, textprops={"fontsize": 9})
        ax.set_title("Overall State Distribution")

        plt.tight_layout()
        return

    def _graph_interval_breakdown(self):
        """Graph 3: State composition per 5-minute interval (stacked bar chart)."""
        df = self._df.copy()

        # Create 5-minute interval bins
        df["interval"] = (df["minutes"] // 5).astype(int) * 5
        df["interval_label"] = df["interval"].apply(lambda x: f"{int(x)}-{int(x+5)} min")

        # Group by interval and sum states
        state_cols = [
            "attentive", "highly_engaged", "briefly_distracted",
            "distracted", "looking_down_notes", "looking_down_extended",
            "drowsy", "yawning"
        ]

        existing_cols = [c for c in state_cols if c in df.columns]
        grouped = df.groupby("interval_label")[existing_cols].sum()

        if grouped.empty:
            return None

        # Colors
        colors_map = {
            "attentive": "#28A745",
            "highly_engaged": "#1B7A34",
            "briefly_distracted": "#FD7E14",
            "distracted": "#DC3545",
            "looking_down_notes": "#FFC107",
            "looking_down_extended": "#E83E8C",
            "drowsy": "#6F42C1",
            "yawning": "#6C757D",
        }
        colors = [colors_map.get(c, "#999999") for c in existing_cols]

        fig, ax = plt.subplots(figsize=(10, 5))
        grouped.plot(kind="bar", stacked=True, ax=ax, color=colors)

        ax.set_xlabel("Time Interval")
        ax.set_ylabel("Frame Count")
        ax.set_title("State Composition Per Interval")
        ax.legend(loc="upper right", fontsize=8)
        plt.xticks(rotation=45)

        plt.tight_layout()
        return

    def _graph_fatigue_indicator(self):
        """Graph 4: Blink rate over time (line chart with threshold)."""
        fig, ax = plt.subplots(figsize=(10, 4))

        ax.plot(self._df["minutes"], self._df["blink_rate"],
                color="#6F42C1", linewidth=2, label="Blink Rate")

        # Threshold line
        ax.axhline(y=25, color="red", linestyle="--", alpha=0.7, label="Fatigue Threshold (25/min)")

        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Blinks per Minute")
        ax.set_title("Fatigue Indicator (Blink Rate)")
        ax.set_ylim(0, max(40, self._df["blink_rate"].max() + 5))
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        return

    def _print_summary(self):
        """Print summary statistics to terminal."""
        df = self._df
        duration_min = df["minutes"].iloc[-1] if len(df) > 1 else 0

        print("\n" + "=" * 50)
        print("  ENGADE — SESSION SUMMARY")
        print("=" * 50)

        print(f"\n  Duration: {duration_min:.1f} minutes")
        print(f"  Data points: {len(df)} intervals")
        print(f"  Average faces: {df['total_faces'].mean():.1f}")

        print(f"\n  Overall Engagement: {df['engagement_score'].mean():.1f}%")
        print(f"  Peak Engagement: {df['engagement_score'].max():.1f}% "
              f"(at {df.loc[df['engagement_score'].idxmax(), 'minutes']:.1f} min)")
        print(f"  Lowest Engagement: {df['engagement_score'].min():.1f}% "
              f"(at {df.loc[df['engagement_score'].idxmin(), 'minutes']:.1f} min)")

        # First half vs second half
        mid = len(df) // 2
        if mid > 0:
            first_half = df.iloc[:mid]["engagement_score"].mean()
            second_half = df.iloc[mid:]["engagement_score"].mean()
            change = second_half - first_half
            direction = "↑" if change > 0 else "↓"
            print(f"\n  First half: {first_half:.1f}%")
            print(f"  Second half: {second_half:.1f}% ({direction}{abs(change):.1f}%)")

        print(f"\n  Average blink rate: {df['blink_rate'].mean():.1f} /min")

        # Collective events
        events = df[df["collective_event"] != "none"]
        if len(events) > 0:
            print(f"  Collective events: {len(events)}")

        print("\n" + "=" * 50)
