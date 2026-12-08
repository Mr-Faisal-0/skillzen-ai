"""
SkillZen AI v2.0 - Analytics Engine
Real-time analytics, supply-vs-demand metrics, and snapshot tracking
"""

from datetime import timedelta
from sqlalchemy import func

from app import db
from app.ai_engine import format_skill_display, normalize_skill
from app.models import (
    Application,
    Company,
    PlatformAnalytics,
    SkillTrend,
    StudentProfileExtended,
    utc_now,
)


class AnalyticsEngine:
    """Analytics and insights engine"""

    @staticmethod
    def _calc_delta(current, previous):
        if previous is None or previous == 0:
            return 0.0
        return round(((current - previous) / previous) * 100.0, 1)

    @staticmethod
    def get_platform_stats():
        """Get overall platform statistics with historical deltas."""
        try:
            total_students = StudentProfileExtended.query.count()
            total_companies = Company.query.filter_by(is_active=True).count()
            total_applications = Application.query.count()
            successful_placements = Application.query.filter_by(status='accepted').count()

            success_rate = (
                (successful_placements / total_applications * 100)
                if total_applications > 0
                else 0.0
            )
            avg_match = db.session.query(func.avg(Application.match_score)).scalar() or 0.0
            avg_completeness = (
                db.session.query(func.avg(StudentProfileExtended.profile_completeness)).scalar()
                or 0.0
            )

            # Compare against previous recorded daily snapshot if available
            recent_snapshots = (
                PlatformAnalytics.query.order_by(PlatformAnalytics.date.desc()).limit(2).all()
            )
            prev = recent_snapshots[1] if len(recent_snapshots) > 1 else None

            return {
                'total_students': total_students,
                'total_companies': total_companies,
                'total_applications': total_applications,
                'successful_placements': successful_placements,
                'success_rate': round(float(success_rate), 2),
                'avg_match_score': round(float(avg_match), 2),
                'avg_profile_completeness': round(float(avg_completeness), 2),
                'deltas': {
                    'students': AnalyticsEngine._calc_delta(
                        total_students, prev.total_students if prev else None
                    ),
                    'companies': AnalyticsEngine._calc_delta(
                        total_companies, prev.active_companies if prev else None
                    ),
                    'applications': AnalyticsEngine._calc_delta(
                        total_applications, prev.total_applications if prev else None
                    ),
                    'match_score': round(
                        float(avg_match) - float(prev.avg_match_score or 0), 1
                    )
                    if prev
                    else 0.0,
                    'completeness': round(
                        float(avg_completeness) - float(prev.avg_profile_completeness or 0), 1
                    )
                    if prev
                    else 0.0,
                },
            }
        except Exception as e:
            print(f"Error getting platform stats: {e}")
            return {}

    @staticmethod
    def _serialize_skill_trend(skill):
        return {
            'id': skill.id,
            'name': skill.skill_name,
            'demand': skill.demand_count or 0,
            'demand_count': skill.demand_count or 0,
            'students': skill.student_count or 0,
            'student_count': skill.student_count or 0,
            'status': skill.trend_status,
            'trend': skill.trend_status,
            'trend_status': skill.trend_status,
            'growth': float(skill.growth_rate or 0.0),
            'growth_rate': float(skill.growth_rate or 0.0),
            'category': skill.category,
            'difficulty': skill.difficulty_level,
            'difficulty_level': skill.difficulty_level,
            'salary_boost': float(skill.avg_salary_boost or 0.0),
            'avg_salary_boost': float(skill.avg_salary_boost or 0.0),
            'description': skill.description,
            'icon': skill.icon,
            'color': skill.color,
            'updated_at': skill.updated_at.isoformat() if skill.updated_at else None,
        }

    @staticmethod
    def get_top_skills(limit=10):
        """Get most in-demand skills"""
        try:
            skills = (
                SkillTrend.query.order_by(SkillTrend.demand_count.desc()).limit(limit).all()
            )
            return [AnalyticsEngine._serialize_skill_trend(s) for s in skills]
        except Exception as e:
            print(f"Error getting top skills: {e}")
            return []

    @staticmethod
    def get_trending_skills(limit=15):
        """Get emerging and hot skills (with fallback to top skills if none marked hot/emerging)."""
        try:
            trending = (
                SkillTrend.query.filter(SkillTrend.trend_status.in_(['emerging', 'hot']))
                .order_by(SkillTrend.growth_rate.desc())
                .limit(limit)
                .all()
            )
            if not trending:
                trending = (
                    SkillTrend.query.order_by(SkillTrend.demand_count.desc()).limit(limit).all()
                )
            return [AnalyticsEngine._serialize_skill_trend(s) for s in trending]
        except Exception as e:
            print(f"Error getting trending skills: {e}")
            return []

    @staticmethod
    def get_skill_gap_market_data(limit=10):
        """Compare company demand vs student supply across top skills."""
        try:
            skills = (
                SkillTrend.query.order_by(SkillTrend.demand_count.desc()).limit(limit).all()
            )
            return [
                {
                    'name': s.skill_name,
                    'demand': s.demand_count or 0,
                    'supply': s.student_count or 0,
                    'gap': max(0, (s.demand_count or 0) - (s.student_count or 0)),
                    'status': s.trend_status,
                }
                for s in skills
            ]
        except Exception as e:
            print(f"Error getting skill gap market data: {e}")
            return []

    @staticmethod
    def get_student_analytics(student_id):
        """Get analytics for specific student"""
        try:
            student = StudentProfileExtended.query.filter_by(user_id=student_id).first()
            if not student:
                return None

            applications = Application.query.filter_by(student_id=student_id).all()

            status_breakdown = {
                'applied': 0,
                'viewed': 0,
                'shortlisted': 0,
                'interview': 0,
                'rejected': 0,
                'accepted': 0,
            }

            for app in applications:
                status_breakdown[app.status] = status_breakdown.get(app.status, 0) + 1

            conversion_rate = (
                (status_breakdown['accepted'] / len(applications) * 100)
                if applications
                else 0.0
            )
            scored_apps = [a.match_score for a in applications if a.match_score is not None]
            avg_score = round(sum(scored_apps) / len(scored_apps), 2) if scored_apps else 0.0

            return {
                'profile_completeness': student.profile_completeness,
                'profile_views': student.profile_views,
                'applications_sent': len(applications),
                'applications_accepted': status_breakdown['accepted'],
                'conversion_rate': round(conversion_rate, 2),
                'status_breakdown': status_breakdown,
                'avg_match_score': avg_score,
            }
        except Exception as e:
            print(f"Error getting student analytics: {e}")
            return None

    @staticmethod
    def get_company_analytics(company_id):
        """Get analytics for specific company"""
        try:
            company = db.session.get(Company, company_id)
            if not company:
                return None

            applications = Application.query.filter_by(company_id=company_id).all()
            scored_apps = [a.match_score for a in applications if a.match_score is not None]

            return {
                'view_count': company.view_count,
                'application_count': len(applications),
                'avg_match_score': round(sum(scored_apps) / len(scored_apps), 2)
                if scored_apps
                else 0.0,
                'acceptance_rate': round(
                    len([a for a in applications if a.status == 'accepted'])
                    / len(applications)
                    * 100,
                    2,
                )
                if applications
                else 0.0,
            }
        except Exception as e:
            print(f"Error getting company analytics: {e}")
            return None

    @staticmethod
    def get_timeline_data(days=30):
        """Get timeline data for charts"""
        try:
            end_date = utc_now().date()
            start_date = end_date - timedelta(days=days)

            analytics = (
                PlatformAnalytics.query.filter(
                    PlatformAnalytics.date >= start_date,
                    PlatformAnalytics.date <= end_date,
                )
                .order_by(PlatformAnalytics.date)
                .all()
            )

            return [
                {
                    'date': a.date.isoformat(),
                    'students': a.total_students,
                    'companies': a.total_companies,
                    'applications': a.total_applications,
                    'placements': a.successful_placements,
                }
                for a in analytics
            ]
        except Exception as e:
            print(f"Error getting timeline data: {e}")
            return []

    @staticmethod
    def record_daily_snapshot():
        """Create or update today's PlatformAnalytics snapshot."""
        try:
            today = utc_now().date()
            snapshot = PlatformAnalytics.query.filter_by(date=today).first()
            is_new = snapshot is None
            if is_new:
                snapshot = PlatformAnalytics(date=today)
                db.session.add(snapshot)

            total_students = StudentProfileExtended.query.count()
            total_companies = Company.query.count()
            active_companies = Company.query.filter_by(is_active=True).count()
            total_applications = Application.query.count()
            successful_placements = Application.query.filter_by(status='accepted').count()
            avg_match = db.session.query(func.avg(Application.match_score)).scalar() or 0.0
            avg_completeness = (
                db.session.query(func.avg(StudentProfileExtended.profile_completeness)).scalar()
                or 0.0
            )

            snapshot.total_students = total_students
            snapshot.active_students = total_students
            snapshot.total_companies = total_companies
            snapshot.active_companies = active_companies
            snapshot.total_applications = total_applications
            snapshot.successful_placements = successful_placements
            snapshot.avg_match_score = round(float(avg_match), 2)
            snapshot.avg_profile_completeness = round(float(avg_completeness), 2)

            db.session.commit()
            return True
        except Exception as e:
            print(f"Error recording daily snapshot: {e}")
            db.session.rollback()
            return False

    @staticmethod
    def update_skill_trends():
        """Update skill trends based on company demands and student profiles."""
        try:
            companies = Company.query.filter_by(is_active=True).all()
            students = StudentProfileExtended.query.all()

            skill_demands = {}
            skill_categories = {}
            for company in companies:
                for skill in company.get_technical_skills():
                    key = normalize_skill(skill)
                    if key:
                        skill_demands[key] = skill_demands.get(key, 0) + 1
                        skill_categories.setdefault(key, 'technical')
                for lang in company.get_programming_languages():
                    key = normalize_skill(lang)
                    if key:
                        skill_demands[key] = skill_demands.get(key, 0) + 1
                        skill_categories.setdefault(key, 'programming')

            student_supplies = {}
            for student in students:
                seen_for_student = set()
                for skill in (
                    student.get_technical_skills() + student.get_programming_languages()
                ):
                    key = normalize_skill(skill)
                    if key and key not in seen_for_student:
                        seen_for_student.add(key)
                        student_supplies[key] = student_supplies.get(key, 0) + 1

            existing_trends = {
                normalize_skill(t.skill_name): t for t in SkillTrend.query.all()
            }

            all_keys = set(skill_demands.keys()) | set(existing_trends.keys())
            for key in all_keys:
                demand = skill_demands.get(key)
                supply = student_supplies.get(key, 0)
                trend = existing_trends.get(key)

                if trend:
                    if demand is not None:
                        old_count = trend.demand_count or 0
                        trend.demand_count = demand
                        if old_count > 0 and old_count != demand:
                            growth = ((demand - old_count) / old_count) * 100.0
                            trend.growth_rate = round(growth, 2)
                            if growth > 50:
                                trend.trend_status = 'hot'
                            elif growth > 20:
                                trend.trend_status = 'emerging'
                            elif growth < -20:
                                trend.trend_status = 'declining'
                            else:
                                trend.trend_status = 'stable'
                    if supply > 0:
                        trend.student_count = supply
                elif demand is not None:
                    trend = SkillTrend(
                        skill_name=format_skill_display(key),
                        demand_count=demand,
                        student_count=supply,
                        category=skill_categories.get(key, 'technical'),
                        trend_status='emerging' if demand >= 2 else 'stable',
                    )
                    db.session.add(trend)

            db.session.commit()
            return True
        except Exception as e:
            print(f"Error updating skill trends: {e}")
            db.session.rollback()
            return False
