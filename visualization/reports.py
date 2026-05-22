"""Report generation module — creates matplotlib graphs and summary from session data."""

import os

import matplotlib.pyplot as plt
import pandas as pd


class ReportGenerator:
    """Generates end-of-session graphs and summary statistics from CSV data."""

    def __init__(self, class_dir, session_id):
        """
        Load session data from the class's sessions.csv, filtered by session_id.

        Args:
            class_dir: Path to the class folder containing sessions.csv.
            session_id: The session ID to filter data for.
        """
        csv_path = os.path.join(class_dir, "sessions.csv")
        self._df = pd.read_csv(csv_path)
        self._df = self._df[self._df["session_id"] == session_id].copy()
        self._df["timestamp"] = pd.to_datetime(self._df["timestamp"])

        start_time = self._df["timestamp"].iloc[0]
        self._df["minutes"] = (self._df["timestamp"] - start_time).dt.total_seconds() / 60

        self._output_dir = class_dir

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
        ax.plot(self._df["minutes"], self._df["engagement_score"], color="#4F46E5", linewidth=2)
        ax.axhspan(70, 100, alpha=0.1, color="green", label="Good (>70%)")
        ax.axhspan(0, 40, alpha=0.1, color="red", label="Low (<40%)")
        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Engagement (%)")
        ax.set_title("Engagement Over Time")
        ax.set_ylim(0, 100)
        ax.legend(loc="lower left")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

    def _graph_state_distribution(self):
        """Graph 2: Overall state distribution (pie chart)."""
        state_cols = ["attentive", "highly_engaged", "briefly_distracted",
                      "distracted", "looking_down_notes", "looking_down_extended",
                      "drowsy", "yawning"]
        totals = {}
        for col in state_cols:
            if col in self._df.columns:
                totals[col] = self._df[col].sum()
        totals = {k: v for k, v in totals.items() if v > 0}
        if not totals:
            return

        colors_map = {
            "attentive": "#10B981", "highly_engaged": "#059669",
            "briefly_distracted": "#F97316", "distracted": "#EF4444",
            "looking_down_notes": "#F59E0B", "looking_down_extended": "#EC4899",
            "drowsy": "#8B5CF6", "yawning": "#6B7280",
        }
        labels = [k.replace("_", " ").title() for k in totals.keys()]
        values = list(totals.values())
        colors = [colors_map.get(k, "#999999") for k in totals.keys()]

        fig, ax = plt.subplots(figsize=(7, 7))
        ax.pie(values, labels=labels, colors=colors, autopct="%1.1f%%",
               startangle=90, textprops={"fontsize": 9})
        ax.set_title("Overall State Distribution")
        plt.tight_layout()

    def _graph_interval_breakdown(self):
        """Graph 3: State composition per 5-minute interval (stacked bar chart)."""
        df = self._df.copy()
        df["interval"] = (df["minutes"] // 5).astype(int) * 5
        df["interval_label"] = df["interval"].apply(lambda x: f"{int(x)}-{int(x+5)} min")

        state_cols = ["attentive", "highly_engaged", "briefly_distracted",
                      "distracted", "looking_down_notes", "looking_down_extended",
                      "drowsy", "yawning"]
        existing_cols = [c for c in state_cols if c in df.columns]
        grouped = df.groupby("interval_label")[existing_cols].sum()
        if grouped.empty:
            return

        colors_map = {
            "attentive": "#10B981", "highly_engaged": "#059669",
            "briefly_distracted": "#F97316", "distracted": "#EF4444",
            "looking_down_notes": "#F59E0B", "looking_down_extended": "#EC4899",
            "drowsy": "#8B5CF6", "yawning": "#6B7280",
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

    def _graph_fatigue_indicator(self):
        """Graph 4: Blink rate over time (line chart with threshold)."""
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(self._df["minutes"], self._df["blink_rate"], color="#8B5CF6", linewidth=2, label="Blink Rate")
        ax.axhline(y=25, color="red", linestyle="--", alpha=0.7, label="Fatigue Threshold (25/min)")
        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Blinks per Minute")
        ax.set_title("Fatigue Indicator (Blink Rate)")
        ax.set_ylim(0, max(40, self._df["blink_rate"].max() + 5))
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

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
        print(f"  Peak Engagement: {df['engagement_score'].max():.1f}%")
        print(f"  Lowest Engagement: {df['engagement_score'].min():.1f}%")

        mid = len(df) // 2
        if mid > 0:
            first_half = df.iloc[:mid]["engagement_score"].mean()
            second_half = df.iloc[mid:]["engagement_score"].mean()
            change = second_half - first_half
            direction = "+" if change > 0 else ""
            print(f"\n  First half: {first_half:.1f}%")
            print(f"  Second half: {second_half:.1f}% ({direction}{change:.1f}%)")

        print(f"\n  Average blink rate: {df['blink_rate'].mean():.1f} /min")
        print("\n" + "=" * 50)
