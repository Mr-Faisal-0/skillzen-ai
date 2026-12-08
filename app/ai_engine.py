"""
SkillZen AI - Standard AI Recommendation Engine & Shared Skill Utilities
"""

import re

# Canonical skill mapping -> list of recognized synonyms (all lowercase)
SKILL_SYNONYMS = {
    # Frontend
    'react': ['reactjs', 'react.js', 'react js', 'react-js'],
    'vue.js': ['vue', 'vuejs', 'vue js', 'vue-js'],
    'angular': ['angularjs', 'angular.js', 'angular js'],
    'next.js': ['next', 'nextjs', 'next js'],
    'html': ['html5'],
    'css': ['css3'],
    'ui/ux design': ['ui/ux', 'ui ux', 'ux design', 'ui design'],

    # Backend
    'node.js': ['node', 'nodejs', 'node js'],
    'express.js': ['express', 'expressjs', 'express js'],
    'django': ['django framework'],
    'flask': ['flask framework'],
    'fastapi': ['fast api'],
    'spring boot': ['spring', 'springboot', 'spring framework'],
    'asp.net': ['aspnet', '.net', 'dotnet'],
    'rest api': ['restful', 'rest apis', 'restful api', 'api development'],
    'graphql': ['graph ql'],
    'microservices': ['microservice', 'micro-services'],

    # Mobile
    'react native': ['react-native', 'reactnative', 'rn'],
    'flutter': ['flutter framework'],
    'android development': ['android', 'android studio'],
    'ios development': ['ios'],

    # AI / ML / Data
    'machine learning': ['ml', 'artificial intelligence', 'ai'],
    'deep learning': ['dl', 'neural networks', 'nn'],
    'nlp': ['natural language processing', 'text processing'],
    'computer vision': ['cv', 'image processing'],
    'data science': ['ds', 'data analytics', 'data analysis'],
    'scikit-learn': ['sklearn', 'scikit learn'],
    'tensorflow': ['tf'],
    'pytorch': ['torch'],
    'business intelligence': ['bi', 'analytics'],

    # Databases
    'sql': ['structured query language'],
    'mysql': ['my sql'],
    'postgresql': ['postgres', 'psql'],
    'mongodb': ['mongo', 'mongo db'],
    'sql server': ['mssql', 'microsoft sql server'],

    # Cloud & DevOps
    'docker': ['containerization', 'containers'],
    'kubernetes': ['k8s', 'container orchestration'],
    'ci/cd': ['cicd', 'continuous integration', 'continuous deployment'],
    'aws': ['amazon web services', 'amazon cloud'],
    'azure': ['microsoft azure', 'ms azure'],
    'google cloud': ['gcp', 'google cloud platform'],
    'git': ['version control'],

    # Programming Languages
    'c++': ['cpp', 'c plus plus'],
    'c#': ['csharp', 'c sharp'],
    'javascript': ['js', 'ecmascript'],
    'typescript': ['ts'],
    'shell script': ['bash', 'shell', 'shell scripting'],

    # Architecture / Practices
    'full stack': ['fullstack', 'full-stack'],
    'backend': ['back end', 'back-end', 'server-side'],
    'frontend': ['front end', 'front-end', 'client-side'],
    'system design': ['distributed systems', 'architecture'],
    'cybersecurity': ['cyber security', 'security', 'infosec'],
    'testing': ['qa', 'unit testing', 'automation testing'],

    # Soft Skills
    'communication': ['verbal communication', 'written communication'],
    'problem solving': ['problem-solving', 'analytical thinking'],
    'teamwork': ['team work', 'collaboration'],
    'presentation skills': ['presentation', 'public speaking'],
}

DISPLAY_OVERRIDES = {
    'html': 'HTML',
    'css': 'CSS',
    'sql': 'SQL',
    'mysql': 'MySQL',
    'postgresql': 'PostgreSQL',
    'mongodb': 'MongoDB',
    'aws': 'AWS',
    'gcp': 'Google Cloud',
    'google cloud': 'Google Cloud',
    'ci/cd': 'CI/CD',
    'nlp': 'NLP',
    'rest api': 'REST API',
    'graphql': 'GraphQL',
    'ui/ux design': 'UI/UX Design',
    'asp.net': 'ASP.NET',
    'node.js': 'Node.js',
    'vue.js': 'Vue.js',
    'express.js': 'Express.js',
    'next.js': 'Next.js',
    'fastapi': 'FastAPI',
    'pytorch': 'PyTorch',
    'tensorflow': 'TensorFlow',
    'scikit-learn': 'Scikit-learn',
    'javascript': 'JavaScript',
    'typescript': 'TypeScript',
    'c++': 'C++',
    'c#': 'C#',
    'ios development': 'iOS Development',
    'github': 'GitHub',
    'gitlab': 'GitLab',
}

_SYNONYM_LOOKUP = {}
for _canonical, _aliases in SKILL_SYNONYMS.items():
    _SYNONYM_LOOKUP[_canonical] = _canonical
    for _alias in _aliases:
        _SYNONYM_LOOKUP[_alias] = _canonical


def normalize_skill(skill):
    """Normalize a skill string to its canonical lowercase representation."""
    if not skill:
        return ''
    cleaned = str(skill).lower().strip()
    return _SYNONYM_LOOKUP.get(cleaned, cleaned)


def format_skill_display(canonical_skill, original_candidates=None):
    """Return a clean human-readable skill label."""
    if not canonical_skill:
        return ''
    if canonical_skill in DISPLAY_OVERRIDES:
        return DISPLAY_OVERRIDES[canonical_skill]
    if original_candidates and canonical_skill in original_candidates:
        return original_candidates[canonical_skill]
    return canonical_skill.title()


def parse_stipend_min(stipend_range):
    """Extract the minimum monthly numeric stipend from strings like '15,000 - 20,000' or '50k'."""
    if not stipend_range:
        return 0
    text = str(stipend_range).lower().replace(',', '')
    matches = re.findall(r'(\d+(?:\.\d+)?)\s*(k)?', text)
    values = []
    for num_str, k_flag in matches:
        try:
            val = float(num_str)
            if k_flag == 'k':
                val *= 1000
            values.append(int(val))
        except ValueError:
            continue
    return min(values) if values else 0


def filter_companies(companies, filters):
    """Filter Company objects according to optional search/location/stipend/duration filters."""
    if not filters:
        return list(companies)

    location = (filters.get('location') or '').strip().lower()
    duration = (filters.get('duration') or '').strip().lower()
    search = (filters.get('search') or '').strip().lower()
    min_stipend = filters.get('min_stipend')
    try:
        min_stipend = int(min_stipend) if min_stipend not in (None, '') else 0
    except (TypeError, ValueError):
        min_stipend = 0

    filtered = []
    for company in companies:
        if location and location not in (company.location or '').lower():
            continue
        if duration and duration not in (company.internship_duration or '').lower():
            continue
        if min_stipend > 0 and parse_stipend_min(company.stipend_range) < min_stipend:
            continue
        if search:
            haystack = ' '.join([
                company.name or '',
                company.description or '',
                company.location or '',
                ' '.join(company.get_technical_skills()),
                ' '.join(company.get_programming_languages()),
            ]).lower()
            if search not in haystack:
                continue
        filtered.append(company)
    return filtered


class SkillZenAI:
    """Standard AI Engine for matching students with companies."""

    @staticmethod
    def normalize_skill(skill):
        return normalize_skill(skill)

    def recommend_companies(self, student_data, companies, filters=None, learning_path_skills=None):
        """
        Generate personalized company recommendations.

        Args:
            student_data (dict): Student profile data
            companies (list): List of Company model objects
            filters (dict, optional): Filter/sort options
            learning_path_skills (set, optional): Normalized skill names with learning paths

        Returns:
            list: Sorted recommendations with scores and gap analysis
        """
        filters = filters or {}
        learning_path_skills = learning_path_skills or set()
        candidate_companies = filter_companies(companies, filters)
        recommendations = []

        for company in candidate_companies:
            eligibility = self._check_eligibility_detail(student_data, company)
            if filters.get('eligible_only') and not eligibility['eligible']:
                continue

            scores = self._calculate_match_scores(student_data, company)
            gap_analysis = self._analyze_skill_gap(
                student_data, company, scores, learning_path_skills
            )

            recommendation = {
                'company': {
                    'id': company.id,
                    'name': company.name,
                    'description': company.description,
                    'location': company.location,
                    'email': company.email,
                    'phone': company.phone,
                    'website': company.website,
                    'min_cgpa': float(company.min_cgpa),
                    'min_sgpa': float(company.min_sgpa),
                    'technical_skills': company.get_technical_skills(),
                    'non_technical_skills': company.get_non_technical_skills(),
                    'programming_languages': company.get_programming_languages(),
                    'duration': company.internship_duration,
                    'stipend_range': company.stipend_range,
                    'stipend_min': parse_stipend_min(company.stipend_range),
                    'is_active': bool(company.is_active),
                    'vtu_approved': bool(company.vtu_approved),
                    'view_count': company.view_count or 0,
                    'application_count': company.application_count or 0,
                },
                'eligible': bool(eligibility['eligible']),
                'eligibility': eligibility,
                'scores': scores,
                'gap_analysis': gap_analysis,
                'ai_engine': 'Standard AI',
            }
            recommendations.append(recommendation)

        sort_by = filters.get('sort_by', 'match')
        eligible_first = filters.get('eligible_first', True)
        self._sort_recommendations(recommendations, sort_by=sort_by, eligible_first=eligible_first)
        return recommendations

    @staticmethod
    def _sort_recommendations(recommendations, sort_by='match', eligible_first=True):
        if sort_by == 'stipend':
            recommendations.sort(
                key=lambda x: (
                    1 if (eligible_first and x['eligible']) else 0,
                    x['company']['stipend_min'],
                    x['scores']['total_score'],
                ),
                reverse=True,
            )
        elif sort_by == 'score':
            recommendations.sort(key=lambda x: x['scores']['total_score'], reverse=True)
        else:
            recommendations.sort(
                key=lambda x: (
                    1 if (eligible_first and x['eligible']) else 0,
                    x['scores']['total_score'],
                ),
                reverse=True,
            )

    def _check_eligibility(self, student_data, company):
        return self._check_eligibility_detail(student_data, company)['eligible']

    def _check_eligibility_detail(self, student_data, company):
        cgpa = float(student_data.get('cgpa', 0))
        sgpa = float(student_data.get('sgpa', cgpa))
        min_cgpa = float(company.min_cgpa or 0)
        min_sgpa = float(company.min_sgpa or 0)
        cgpa_ok = cgpa >= min_cgpa
        sgpa_ok = sgpa >= min_sgpa
        return {
            'eligible': bool(cgpa_ok and sgpa_ok),
            'cgpa_ok': bool(cgpa_ok),
            'sgpa_ok': bool(sgpa_ok),
            'cgpa_gap': round(max(0.0, min_cgpa - cgpa), 2),
            'sgpa_gap': round(max(0.0, min_sgpa - sgpa), 2),
        }

    def _calculate_match_scores(self, student_data, company):
        """Calculate detailed normalized matching scores."""
        company_tech_raw = company.get_technical_skills()
        company_soft_raw = company.get_non_technical_skills()
        company_lang_raw = company.get_programming_languages()

        company_tech_map = {normalize_skill(s): s for s in company_tech_raw if s}
        company_soft_map = {normalize_skill(s): s for s in company_soft_raw if s}
        company_lang_map = {normalize_skill(s): s for s in company_lang_raw if s}

        student_tech = {normalize_skill(s) for s in student_data.get('technical_skills', []) if s}
        student_soft = {normalize_skill(s) for s in student_data.get('non_technical_skills', []) if s}
        student_lang = {normalize_skill(s) for s in student_data.get('programming_languages', []) if s}

        # Technical skills match
        tech_matched_keys = [k for k in company_tech_map if k in student_tech]
        tech_missing_keys = [k for k in company_tech_map if k not in student_tech]
        tech_matched = [format_skill_display(k, company_tech_map) for k in tech_matched_keys]
        tech_missing = [format_skill_display(k, company_tech_map) for k in tech_missing_keys]
        tech_score = (len(tech_matched_keys) / len(company_tech_map) * 100.0) if company_tech_map else 100.0

        # Programming languages match
        lang_matched_keys = [k for k in company_lang_map if k in student_lang]
        lang_missing_keys = [k for k in company_lang_map if k not in student_lang]
        lang_matched = [format_skill_display(k, company_lang_map) for k in lang_matched_keys]
        lang_missing = [format_skill_display(k, company_lang_map) for k in lang_missing_keys]
        lang_score = (len(lang_matched_keys) / len(company_lang_map) * 100.0) if company_lang_map else 100.0

        # Non-technical skills match
        if company_soft_map:
            soft_matched_keys = [k for k in company_soft_map if k in student_soft]
            soft_missing_keys = [k for k in company_soft_map if k not in student_soft]
            non_tech_matched = [format_skill_display(k, company_soft_map) for k in soft_matched_keys]
            non_tech_missing = [format_skill_display(k, company_soft_map) for k in soft_missing_keys]
            non_tech_score = len(soft_matched_keys) / len(company_soft_map) * 100.0
        else:
            non_tech_matched = []
            non_tech_missing = []
            non_tech_score = 100.0

        cgpa = float(student_data.get('cgpa', 0))
        cgpa_score = min(100.0, max(0.0, (cgpa / 10.0) * 100.0))

        # Weighted total: 30% CGPA, 40% Technical Skills, 20% Languages, 10% Soft Skills
        total_score = (
            cgpa_score * 0.30
            + tech_score * 0.40
            + lang_score * 0.20
            + non_tech_score * 0.10
        )

        return {
            'total_score': float(round(total_score, 2)),
            'cgpa_score': float(round(cgpa_score, 2)),
            'technical_skills_score': float(round(tech_score, 2)),
            'technical_score': float(round(tech_score, 2)),
            'programming_languages_score': float(round(lang_score, 2)),
            'language_score': float(round(lang_score, 2)),
            'non_technical_skills_score': float(round(non_tech_score, 2)),
            'soft_skills_score': float(round(non_tech_score, 2)),
            'tech_skills_matched': tech_matched,
            'tech_skills_missing': tech_missing,
            'lang_matched': lang_matched,
            'lang_missing': lang_missing,
            'non_tech_matched': non_tech_matched,
            'non_tech_missing': non_tech_missing,
        }

    def _analyze_skill_gap(self, student_data, company, scores, learning_path_skills=None):
        """Generate actionable skill gap analysis."""
        learning_path_skills = learning_path_skills or set()
        missing_tech = scores['tech_skills_missing']
        missing_lang = scores['lang_missing']
        missing_non_tech = scores['non_tech_missing']

        priority_actions = []

        if float(student_data.get('cgpa', 0)) < float(company.min_cgpa or 0):
            cgpa_gap = float(company.min_cgpa) - float(student_data.get('cgpa', 0))
            priority_actions.append({
                'priority': 'CRITICAL',
                'action': f'Improve CGPA by {cgpa_gap:.1f} points to {company.min_cgpa}',
                'impact': 'Required for eligibility',
                'category': 'academic',
                'skill': None,
                'has_learning_path': False,
            })

        for skill in missing_tech[:3]:
            priority_actions.append({
                'priority': 'HIGH',
                'action': f'Learn {skill}',
                'impact': '+15% match score',
                'category': 'technical',
                'skill': skill,
                'has_learning_path': normalize_skill(skill) in learning_path_skills,
            })

        for lang in missing_lang[:2]:
            priority_actions.append({
                'priority': 'MEDIUM',
                'action': f'Learn {lang}',
                'impact': '+10% match score',
                'category': 'programming',
                'skill': lang,
                'has_learning_path': normalize_skill(lang) in learning_path_skills,
            })

        for skill in missing_non_tech[:2]:
            priority_actions.append({
                'priority': 'LOW',
                'action': f'Improve {skill}',
                'impact': '+5% match score',
                'category': 'soft_skills',
                'skill': skill,
                'has_learning_path': normalize_skill(skill) in learning_path_skills,
            })

        return {
            'overall_match': float(scores['total_score']),
            'priority_actions': priority_actions,
            'total_gaps': len(missing_tech) + len(missing_lang) + len(missing_non_tech),
            'recommendation': self._get_recommendation_text(scores['total_score']),
        }

    def _get_recommendation_text(self, score):
        if score >= 90:
            return "Excellent match! Apply immediately."
        elif score >= 75:
            return "Great match! Strong candidate."
        elif score >= 60:
            return "Good match! Consider applying."
        elif score >= 50:
            return "Fair match. Improve key skills first."
        else:
            return "Low match. Significant skill gap exists."
