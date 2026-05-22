"""Methodology effectiveness report — analyzes which teaching methods boost engagement."""

import os

import pandas as pd


class MethodologyReport:
    """Analyzes event markers to determine which teaching interventions work best."""

    def __init__(self, sessions_dir):
        """
        Initialize with path to class directory.

        Args:
            sessions_dir: Path to the class folder containing events.csv.
        """
        self._sessions_dir = sessions_dir

    def analyze_session_by_id(self, dir_path, session_id):
        """
        Analyze events for a specific session by ID.

        Args:
            dir_path: Path to the class folder.
            session_id: Session ID to filter events.

        Returns:
            Dict with methodology analysis or None if no events found.
        """
        events_path = os.path.join(dir_path, "events.csv")

        if not os.path.exists(events_path):
            return None

        try:
            events_df = pd.read_csv(events_path, keep_default_na=False)
        except Exception:
            return None

        if events_df.empty:
            return None

        # Filter by session_id
        if "session_id" in events_df.columns:
            events_df["session_id"] = events_df["session_id"].astype(str)
            events_df = events_df[events_df["session_id"] == str(session_id)]

        if events_df.empty:
            return None

        # Exclude 'lecture_resumed' — it's a mode toggle, not a teaching method
        events_df = events_df[events_df["event_type"] != "lecture_resumed"]

        if events_df.empty:
            return None

        # Filter out events without engagement_after
        valid_events = events_df[events_df["engagement_after"] != "N/A"].copy()
        if valid_events.empty:
            return {"summary": pd.DataFrame(), "best_method": None, "best_boost": 0,
                    "worst_method": None, "total_events": 0, "events_df": pd.DataFrame(),
                    "all_events_count": len(events_df)}

        valid_events["engagement_before"] = pd.to_numeric(valid_events["engagement_before"])
        valid_events["engagement_after"] = pd.to_numeric(valid_events["engagement_after"])
        valid_events["boost"] = valid_events["engagement_after"] - valid_events["engagement_before"]

        # Group by event type
        summary = valid_events.groupby("event_type").agg(
            count=("boost", "count"),
            avg_boost=("boost", "mean"),
            avg_before=("engagement_before", "mean"),
            avg_after=("engagement_after", "mean"),
            max_boost=("boost", "max"),
        ).round(1)

        summary = summary.sort_values("avg_boost", ascending=False)

        best_method = summary.index[0] if len(summary) > 0 else None
        worst_method = summary.index[-1] if len(summary) > 1 else None

        return {
            "summary": summary,
            "best_method": best_method,
            "best_boost": summary.iloc[0]["avg_boost"] if best_method else 0,
            "worst_method": worst_method,
            "total_events": len(valid_events),
            "events_df": valid_events,
        }

    def analyze_session(self, session_csv_path):
        """Legacy method — analyze using file path (backward compatible)."""
        session_dir = os.path.dirname(session_csv_path)
        events_path = os.path.join(session_dir, "events.csv")

        if not os.path.exists(events_path):
            return None

        try:
            events_df = pd.read_csv(events_path)
        except Exception:
            return None

        if events_df.empty:
            return None

        valid_events = events_df[events_df["engagement_after"] != "N/A"].copy()
        if valid_events.empty:
            return None

        valid_events["engagement_before"] = pd.to_numeric(valid_events["engagement_before"])
        valid_events["engagement_after"] = pd.to_numeric(valid_events["engagement_after"])
        valid_events["boost"] = valid_events["engagement_after"] - valid_events["engagement_before"]

        summary = valid_events.groupby("event_type").agg(
            count=("boost", "count"),
            avg_boost=("boost", "mean"),
            avg_before=("engagement_before", "mean"),
            avg_after=("engagement_after", "mean"),
            max_boost=("boost", "max"),
        ).round(1)

        summary = summary.sort_values("avg_boost", ascending=False)
        best_method = summary.index[0] if len(summary) > 0 else None

        return {
            "summary": summary,
            "best_method": best_method,
            "best_boost": summary.iloc[0]["avg_boost"] if best_method else 0,
            "worst_method": summary.index[-1] if len(summary) > 1 else None,
            "total_events": len(valid_events),
            "events_df": valid_events,
        }

    def generate_recommendations(self, analysis):
        """Generate text recommendations from methodology analysis."""
        if not analysis or analysis.get("total_events", 0) == 0:
            return ["No event markers recorded. Use keys 1-4 during sessions to mark teaching moments."]

        recommendations = []
        summary = analysis["summary"]

        if summary.empty:
            return ["Events were marked but ended before engagement could be measured (need 30 sec after each event)."]

        if analysis["best_method"]:
            best = analysis["best_method"]
            boost = analysis["best_boost"]
            recommendations.append(
                f"Your most effective method is '{best}' "
                f"(average +{boost:.1f}% engagement boost)."
            )

        negative = summary[summary["avg_boost"] < 0] if "avg_boost" in summary.columns else pd.DataFrame()
        if not negative.empty:
            for method in negative.index:
                drop = summary.loc[method, "avg_boost"]
                recommendations.append(
                    f"'{method}' showed a {drop:.1f}% engagement DROP. "
                    f"Consider adjusting how you use this."
                )

        if "question" in summary.index:
            q_count = summary.loc["question", "count"]
            q_boost = summary.loc["question", "avg_boost"]
            if q_boost > 5:
                recommendations.append(
                    f"Questions are effective (+{q_boost:.1f}%). "
                    f"You asked {int(q_count)} this session. Consider asking more frequently."
                )

        if len(summary) < 3:
            recommendations.append(
                "Try using more intervention types (questions, activities, discussions) "
                "to find what works best for your class."
            )

        return recommendations
