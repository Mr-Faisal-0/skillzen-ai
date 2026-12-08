"""
SkillZen AI - Standard AI Recommendation Engine, Skill Taxonomy & Shared Utilities
"""

import re

# Structured multi-domain skill taxonomy
TECHNICAL_SKILL_CATEGORIES = {
    'Software, AI & Data': {
        'Programming & Development': [
            'Web Development', 'Mobile Development', 'APIs', 'REST API', 'GraphQL',
            'Microservices', 'System Design', 'HTML', 'CSS', 'React', 'Angular',
            'Vue.js', 'Next.js', 'Node.js', 'Express.js', 'Django', 'Flask',
            'FastAPI', 'Spring Boot', 'ASP.NET', 'Android Development',
            'iOS Development', 'React Native', 'Flutter', 'Git', 'GitHub',
            'GitLab', 'Testing',
        ],
        'AI & Automation': [
            'Machine Learning', 'Deep Learning', 'Generative AI',
            'Prompt Engineering', 'Workflow Automation', 'NLP', 'Computer Vision',
            'TensorFlow', 'PyTorch', 'Scikit-learn',
        ],
        'Data & Databases': [
            'SQL', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle',
            'SQL Server', 'Firebase', 'Cassandra', 'DynamoDB', 'Pandas',
            'NumPy', 'Data Analysis', 'Data Engineering',
            'Business Intelligence', 'Data Visualization',
        ],
    },
    'Cloud, Security & IT': {
        'Cloud & DevOps': [
            'Cloud Computing', 'Multi-Cloud', 'FinOps', 'AWS', 'Azure',
            'Google Cloud', 'CI/CD', 'Containerization', 'Docker',
            'Kubernetes', 'Jenkins', 'Infrastructure as Code', 'Terraform',
        ],
        'Cybersecurity': [
            'Cybersecurity', 'Threat Detection', 'Zero-Trust Security',
            'Encryption', 'Network & System Defense',
        ],
        'IT & Systems': [
            'Networking', 'Operating Systems', 'Hardware Troubleshooting',
            'IT Governance',
        ],
    },
    'Design, Product & Business Tools': {
        'Design & UX': [
            'UI/UX Design', 'Wireframing', 'Prototyping', 'Figma', 'Adobe XD',
            'Graphic Design', 'Video Editing',
        ],
        'Marketing & Analytics': [
            'SEO', 'Digital Marketing Analytics', 'Campaign Tracking',
            'CRM Platforms',
        ],
        'Project & Office Productivity': [
            'Agile/Scrum Tools', 'Agile', 'Scrum', 'Spreadsheets',
            'Presentations', 'Technical Documentation',
        ],
    },
    'Industry-Specific Skills': {
        'Healthcare': [
            'Operating Medical Equipment', 'Taking Vital Signs',
            'Electronic Health Records',
        ],
        'Finance & Operations': [
            'Accounting Software', 'Financial Modeling',
            'Supply Chain & ERP Systems',
        ],
        'Engineering & Trades': [
            'CAD/Design Tools', 'Equipment Maintenance', 'Safety Compliance',
        ],
    },
}

TECHNICAL_SKILLS_CATALOG = sorted({
    skill
    for domain in TECHNICAL_SKILL_CATEGORIES.values()
    for skills in domain.values()
    for skill in skills
})

PROGRAMMING_LANGUAGES_CATALOG = sorted([
    'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C', 'C#',
    'Go', 'Rust', 'Kotlin', 'Swift', 'Dart', 'SQL', 'R', 'MATLAB',
    'Scala', 'Ruby', 'PHP', 'Perl', 'Shell Script', 'HTML/CSS',
    'Julia', 'SAS', 'VBA', 'Solidity',
])

NON_TECHNICAL_SKILLS_CATALOG = sorted([
    'Communication', 'Leadership', 'Teamwork', 'Problem Solving',
    'Critical Thinking', 'Time Management', 'Adaptability', 'Creativity',
    'Presentation Skills', 'Project Management', 'Research', 'Documentation',
    'Analytical Skills', 'Decision Making', 'Conflict Resolution', 'Innovation',
    'Negotiation', 'Stakeholder Management', 'Client Communication',
    'Strategic Thinking', 'Attention to Detail', 'Mentoring',
    'Cross-Functional Collaboration', 'Emotional Intelligence', 'Agile Mindset',
    'Financial Acumen', 'Patient Care & Empathy', 'Safety & Compliance Mindset',
])

# Canonical skill mapping -> list of recognized synonyms (all lowercase)
SKILL_SYNONYMS = {
    # Software, AI & Data
    'web development': ['web dev', 'web and mobile development', 'frontend', 'full stack', 'fullstack'],
    'mobile development': ['mobile app development', 'mobile apps'],
    'apis': ['api', 'api integration', 'web apis'],
    'rest api': ['restful', 'rest apis', 'restful api', 'api development'],
    'graphql': ['graph ql'],
    'microservices': ['microservice', 'micro-services'],
    'system design': ['distributed systems', 'architecture'],
    'react': ['reactjs', 'react.js', 'react js', 'react-js'],
    'vue.js': ['vue', 'vuejs', 'vue js', 'vue-js'],
    'angular': ['angularjs', 'angular.js', 'angular js'],
    'next.js': ['next', 'nextjs', 'next js'],
    'html': ['html5'],
    'css': ['css3'],
    'node.js': ['node', 'nodejs', 'node js'],
    'express.js': ['express', 'expressjs', 'express js'],
    'django': ['django framework'],
    'flask': ['flask framework'],
    'fastapi': ['fast api'],
    'spring boot': ['spring', 'springboot', 'spring framework'],
    'asp.net': ['aspnet', '.net', 'dotnet'],
    'react native': ['react-native', 'reactnative', 'rn'],
    'flutter': ['flutter framework'],
    'android development': ['android', 'android studio'],
    'ios development': ['ios'],
    'git': ['version control'],
    'testing': ['qa', 'unit testing', 'automation testing'],

    'machine learning': ['ml', 'artificial intelligence', 'ai'],
    'deep learning': ['dl', 'neural networks', 'nn'],
    'generative ai': ['genai', 'gen ai', 'llm', 'llms', 'large language models'],
    'prompt engineering': ['prompting', 'prompt design'],
    'workflow automation': ['automation', 'rpa', 'zapier', 'n8n', 'make'],
    'nlp': ['natural language processing', 'text processing'],
    'computer vision': ['cv', 'image processing'],
    'scikit-learn': ['sklearn', 'scikit learn'],
    'tensorflow': ['tf'],
    'pytorch': ['torch'],

    'sql': ['structured query language'],
    'mysql': ['my sql'],
    'postgresql': ['postgres', 'psql'],
    'mongodb': ['mongo', 'mongo db'],
    'sql server': ['mssql', 'microsoft sql server'],
    'data analysis': ['data analytics', 'analytics'],
    'data engineering': ['etl', 'data pipelines', 'airflow', 'spark'],
    'business intelligence': ['bi', 'power bi', 'looker'],
    'data visualization': ['dataviz', 'tableau', 'charts', 'dashboards'],

    # Cloud, Security & IT
    'cloud computing': ['cloud', 'multi cloud'],
    'multi-cloud': ['multi cloud', 'hybrid cloud'],
    'finops': ['cloud finops', 'cloud cost optimization'],
    'aws': ['amazon web services', 'amazon cloud'],
    'azure': ['microsoft azure', 'ms azure'],
    'google cloud': ['gcp', 'google cloud platform'],
    'ci/cd': ['cicd', 'continuous integration', 'continuous deployment'],
    'containerization': ['containers', 'container orchestration'],
    'docker': ['docker containers'],
    'kubernetes': ['k8s'],
    'infrastructure as code': ['iac', 'cloudformation', 'ansible'],
    'cybersecurity': ['cyber security', 'security', 'infosec'],
    'threat detection': ['soc', 'siem', 'threat hunting'],
    'zero-trust security': ['zero trust', 'ztna'],
    'encryption': ['cryptography', 'tls', 'pki'],
    'network & system defense': ['network and system defense', 'endpoint security', 'firewall'],
    'networking': ['tcp/ip', 'dns', 'computer networks'],
    'operating systems': ['linux', 'unix', 'windows server'],
    'hardware troubleshooting': ['hardware repair', 'pc troubleshooting'],
    'it governance': ['cobit', 'itil', 'compliance governance'],

    # Design, Product & Business Tools
    'ui/ux design': ['ui/ux', 'ui ux', 'ux design', 'ui design'],
    'wireframing': ['wireframes', 'low-fidelity prototyping'],
    'prototyping': ['interactive prototypes', 'clickable prototypes'],
    'graphic design': ['illustrator', 'photoshop', 'canva'],
    'video editing': ['premiere pro', 'after effects', 'davinci resolve'],
    'seo': ['search engine optimization'],
    'digital marketing analytics': ['google analytics', 'marketing analytics'],
    'campaign tracking': ['utm tracking', 'attribution', 'ad analytics'],
    'crm platforms': ['crm', 'salesforce', 'hubspot', 'zoho crm'],
    'agile/scrum tools': ['jira', 'trello', 'asana', 'linear'],
    'spreadsheets': ['excel', 'microsoft excel', 'google sheets'],
    'presentations': ['powerpoint', 'google slides', 'keynote'],
    'technical documentation': ['api docs', 'confluence', 'markdown docs'],

    # Industry-Specific Skills
    'operating medical equipment': ['medical devices', 'clinical equipment'],
    'taking vital signs': ['patient vitals', 'clinical vitals'],
    'electronic health records': ['ehr', 'emr', 'hl7', 'fhir'],
    'accounting software': ['tally', 'quickbooks', 'xero'],
    'financial modeling': ['valuation', 'dcf', 'financial analysis'],
    'supply chain & erp systems': ['erp', 'sap', 'supply chain', 'oracle erp'],
    'cad/design tools': ['cad', 'autocad', 'solidworks', 'catia', 'fusion 360'],
    'equipment maintenance': ['preventive maintenance', 'machinery maintenance'],
    'safety compliance': ['osha', 'iso 45001', 'ehs'],

    # Programming Languages
    'c++': ['cpp', 'c plus plus'],
    'c#': ['csharp', 'c sharp'],
    'javascript': ['js', 'ecmascript'],
    'typescript': ['ts'],
    'shell script': ['bash', 'shell', 'shell scripting'],
    'html/css': ['html css', 'html5/css3'],

    # Soft Skills
    'communication': ['verbal communication', 'written communication'],
    'problem solving': ['problem-solving', 'analytical thinking'],
    'teamwork': ['team work', 'collaboration'],
    'presentation skills': ['presentation', 'public speaking'],
}

# Semantic domain cluster tags for richer TF-IDF generalization
DOMAIN_CLUSTER_TAGS = {}
for _domain_name, _subcats in TECHNICAL_SKILL_CATEGORIES.items():
    _domain_token = re.sub(r'[^a-z0-9]+', '_', _domain_name.lower()).strip('_')
    for _subcat_name, _skills in _subcats.items():
        _sub_token = re.sub(r'[^a-z0-9]+', '_', _subcat_name.lower()).strip('_')
        for _sk in _skills:
            DOMAIN_CLUSTER_TAGS[_sk.lower()] = f'{_domain_token} {_sub_token}'

DISPLAY_OVERRIDES = {
    'html': 'HTML',
    'css': 'CSS',
    'html/css': 'HTML/CSS',
    'sql': 'SQL',
    'mysql': 'MySQL',
    'postgresql': 'PostgreSQL',
    'mongodb': 'MongoDB',
    'aws': 'AWS',
    'gcp': 'Google Cloud',
    'google cloud': 'Google Cloud',
    'ci/cd': 'CI/CD',
    'nlp': 'NLP',
    'apis': 'APIs',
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
    'generative ai': 'Generative AI',
    'finops': 'FinOps',
    'seo': 'SEO',
    'crm platforms': 'CRM Platforms',
    'agile/scrum tools': 'Agile/Scrum Tools',
    'supply chain & erp systems': 'Supply Chain & ERP Systems',
    'cad/design tools': 'CAD/Design Tools',
    'it governance': 'IT Governance',
    'vba': 'VBA',
    'sas': 'SAS',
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


def get_domain_tags(canonical_skill):
    """Return domain cluster tokens for a normalized skill."""
    return DOMAIN_CLUSTER_TAGS.get(canonical_skill, '')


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
                ' '.join(company.get_non_technical_skills()),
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

            recommendations.append({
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
            })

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
        company_tech_raw = company.get_technical_skills()
        company_soft_raw = company.get_non_technical_skills()
        company_lang_raw = company.get_programming_languages()

        company_tech_map = {normalize_skill(s): s for s in company_tech_raw if s}
        company_soft_map = {normalize_skill(s): s for s in company_soft_raw if s}
        company_lang_map = {normalize_skill(s): s for s in company_lang_raw if s}

        student_tech = {normalize_skill(s) for s in student_data.get('technical_skills', []) if s}
        student_soft = {normalize_skill(s) for s in student_data.get('non_technical_skills', []) if s}
        student_lang = {normalize_skill(s) for s in student_data.get('programming_languages', []) if s}

        tech_matched_keys = [k for k in company_tech_map if k in student_tech]
        tech_missing_keys = [k for k in company_tech_map if k not in student_tech]
        tech_matched = [format_skill_display(k, company_tech_map) for k in tech_matched_keys]
        tech_missing = [format_skill_display(k, company_tech_map) for k in tech_missing_keys]
        tech_score = (len(tech_matched_keys) / len(company_tech_map) * 100.0) if company_tech_map else 100.0

        lang_matched_keys = [k for k in company_lang_map if k in student_lang]
        lang_missing_keys = [k for k in company_lang_map if k not in student_lang]
        lang_matched = [format_skill_display(k, company_lang_map) for k in lang_matched_keys]
        lang_missing = [format_skill_display(k, company_lang_map) for k in lang_missing_keys]
        lang_score = (len(lang_matched_keys) / len(company_lang_map) * 100.0) if company_lang_map else 100.0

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
