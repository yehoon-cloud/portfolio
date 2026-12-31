
import datetime
from Mentalhealth_resources import RESOURCES

class Dashboard:
    CATEGORY_TOPICS = {
        "Physical Well-Being": ["Sleep"],
        "Emotional Well-Being": ["Stress", "Anxiety"],
        "Healthy Habits": ["Sleep"],
        "Social Support & Safety": ["Social Well-Being"],
        "Life Balance & Self-Care": ["Self-Care"]
    }

    def __init__(self, database, user_id = None, activity_manager = None):
        self.database = database
        self.user_id = user_id
        self.activity_manager = activity_manager

    def get_latest_summary(self):
        latest_check_in = self.database.get_latest_check_in(self.user_id)

        if latest_check_in is None:
            return None

        check_in_id, date_created, total_score = latest_check_in

        category_scores = self.database.get_category_scores(check_in_id)

        return {
            "check_in_id": check_in_id,
            "date": date_created,
            "total_score": total_score,
            "category_scores": dict(category_scores)
        }

    def get_username(self):
        return self.database.get_username(self.user_id)

    def get_score_history(self):
        check_ins = self.database.get_all_check_ins(self.user_id)

        return [
            {
                "check_in_id": check_in_id,
                "date": date_created,
                "total_score": total_score
            }
            for check_in_id, date_created, total_score in check_ins
        ]

    def get_profile_stats(self):
        check_ins = self.database.get_all_check_ins(self.user_id)

        if not check_ins:
            return None

        scores = [total_score for _, _, total_score in check_ins]

        return {
            "total_check_ins": len(check_ins),
            "average_score": sum(scores) / len(scores),
            "best_score": max(scores),
            "lowest_score": min(scores),
            "last_check_in": check_ins[-1][1]
        }

    def get_check_in_streak(self, today = None):
        if today is None:
            today = datetime.date.today()

        check_ins = self.database.get_all_check_ins(self.user_id)
        check_in_days = {
            datetime.date.fromisoformat(date_created)
            for _, date_created, _ in check_ins
        }

        day = today
        if day not in check_in_days:
            day = today - datetime.timedelta(days = 1)

        streak = 0
        while day in check_in_days:
            streak += 1
            day -= datetime.timedelta(days = 1)

        return streak

    def get_completed_activities(self, limit = None):
        if self.activity_manager is None:
            return []

        completions = self.activity_manager.get_user_completion(self.user_id)
        completed_activities = []

        for activity_id, date_completed in completions:
            activity = self.activity_manager.get_activity(activity_id)
            title = activity["title"] if activity else "Unknown activity"

            completed_activities.append({
                "title": title,
                "date": date_completed
            })

        if limit is not None:
            return completed_activities[:limit]

        return completed_activities

    def get_check_in_details(self, check_in_id):
        check_in = self.database.get_check_in(check_in_id, self.user_id)

        if check_in is None:
            return None

        category_scores = self.database.get_category_scores(check_in_id)
        responses = self.database.get_responses(check_in_id)

        return {
            "check_in_id": check_in[0],
            "date": check_in[1],
            "total_score": check_in[2],
            "category_scores": dict(category_scores),
            "responses": responses
        }

    def get_category_history(self, category):
        check_ins = self.database.get_all_check_ins(self.user_id)
        history = []

        for check_in_id, date_created, _ in check_ins:
            category_scores = self.database.get_category_scores(check_in_id)

            for saved_category, score in category_scores:
                if saved_category == category:
                    history.append({
                        "date": date_created,
                        "score": score
                    })

        return history

    def get_category_averages(self):
        check_ins = self.database.get_all_check_ins(self.user_id)
        category_totals = {}
        category_counts = {}

        for check_in_id, _, _ in check_ins:
            category_scores = self.database.get_category_scores(check_in_id)

            for category, score in category_scores:
                category_totals[category] = (
                    category_totals.get(category, 0) + score
                )

                category_counts[category] = (
                    category_counts.get(category, 0) + 1
                )

        return {
            category: category_totals[category] / category_counts[category]
            for category in category_totals
        }

    def get_weekly_category_scores(self, days = 7, today = None):
        if today is None:
            today = datetime.date.today()

        start = today - datetime.timedelta(days = days - 1)
        check_ins_by_day = {}

        for check_in_id, date_created, _ in self.database.get_all_check_ins(self.user_id):
            day = datetime.date.fromisoformat(date_created)

            if not start <= day <= today:
                continue

            category_points = {}
            for _, category, _, score, _ in self.database.get_responses(check_in_id):
                category_points[category] = category_points.get(category, 0) + score

            check_ins_by_day.setdefault(day, []).append(category_points)

        week = []
        for offset in range(days):
            day = start + datetime.timedelta(days = offset)
            check_ins = check_ins_by_day.get(day)

            if check_ins is None:
                week.append({"date": day.isoformat(), "total": None, "categories": None})
                continue

            categories = {}
            for category_points in check_ins:
                for category, points in category_points.items():
                    categories[category] = categories.get(category, 0) + points / len(check_ins)

            week.append({
                "date": day.isoformat(),
                "total": sum(categories.values()),
                "categories": categories
            })

        return week

    def get_lowest_categories(self, limit = 2):
        category_avgs = self.get_category_averages()

        sorted_categories = sorted(
            category_avgs.items(),
            key = lambda item: item[1]
        )
        return sorted_categories[:limit]

    def get_latest_category_scores(self):
        check_ins = self.database.get_all_check_ins(self.user_id)

        if not check_ins:
            return {}

        latest_id = check_ins[-1][0]
        return dict(self.database.get_category_scores(latest_id))

    def get_recommendations(self, limit = 2, threshold = 3):
        latest_scores = self.get_latest_category_scores()

        low_categories = sorted(
            [
                (category, score)
                for category, score in latest_scores.items()
                if score <= threshold
            ],
            key = lambda item: item[1]
        )
        lowest_categories = low_categories[:limit]
        recommendations = []

        for category, score in lowest_categories:
            topics = self.CATEGORY_TOPICS.get(category, [])

            resources = []

            for topic in topics:
                resources.extend(RESOURCES.get(topic, []))

            recommendations.append({
                "category": category,
                "score": score,
                "resources": resources
            })
        return recommendations

    def has_completed_check_in_today(self):
        today = datetime.date.today().isoformat()
        check_ins = self.database.get_all_check_ins(self.user_id)

        for _, date_created, _ in check_ins:
            if date_created == today:
                return True

        return False

    def get_comparison_options(self):
        check_ins = self.database.get_all_check_ins(self.user_id)

        return [
            {
                "check_in_id": check_in_id,
                "date": date_created,
                "total_score": total_score
            }
            for check_in_id, date_created, total_score in reversed(check_ins[:-1])
        ]

    def get_survey_comparison(self, previous_check_in_id = None):
        check_ins = self.database.get_all_check_ins(self.user_id)

        if len(check_ins) < 2:
            return None

        latest_check_in = check_ins[-1]

        if previous_check_in_id is None:
            previous_check_in = check_ins[-2]
        else:
            previous_check_in = next(
                (check_in for check_in in check_ins[:-1] if check_in[0] == previous_check_in_id),
                None
            )

            if previous_check_in is None:
                return None

        latest_id, latest_date, latest_score = latest_check_in
        previous_id, previous_date, previous_score = previous_check_in

        latest_categories = dict(self.database.get_category_scores(latest_id))
        previous_categories = dict(self.database.get_category_scores(previous_id))

        comparison = {
            "latest_date": latest_date,
            "previous_date": previous_date,
            "latest_score": latest_score,
            "previous_score": previous_score,
            "score_change": latest_score - previous_score,
            "score_change_percent": ((latest_score - previous_score) / previous_score * 100) if previous_score > 0 else 0,
            "categories": {}
        }

        for category in latest_categories:
            latest_cat_score = latest_categories.get(category, 0)
            previous_cat_score = previous_categories.get(category, 0)
            change = latest_cat_score - previous_cat_score
            change_percent = (change / previous_cat_score * 100) if previous_cat_score > 0 else 0

            comparison["categories"][category] = {
                "latest": latest_cat_score,
                "previous": previous_cat_score,
                "change": change,
                "change_percent": change_percent
            }

        return comparison

    def get_trend_indicator(self, change):
        if change > 0:
            return "↑"
        elif change < 0:
            return "↓"
        else:
            return "→"

    def get_recommended_activities(self, limit = 2):
        if self.activity_manager is None:
            return []

        lowest_categories = self.get_lowest_categories(limit)
        recommended_activities = []

        for category, score in lowest_categories:
            activities = (
                self.activity_manager.get_activities_for_category(category)
            )

            for activity in activities:
                recommended_activities.append({
                    "category": category,
                    "score": score,
                    "activity": activity
                })

        return recommended_activities