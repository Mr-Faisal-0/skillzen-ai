import unittest

from app.ai_engine import SkillZenAI, normalize_skill, parse_stipend_min
from app.ai_engine_advanced import AdvancedAI
from app.models import Company


def _make_company(**kwargs):
    c = Company(
        id=kwargs.get('id', 1),
        name=kwargs.get('name', 'TestCorp'),
        description=kwargs.get('description', 'Cloud & backend internship'),
        location=kwargs.get('location', 'Bangalore, Karnataka'),
        email='hr@testcorp.com',
        phone='+91-80-12345678',
        website='https://testcorp.example.com',
        min_cgpa=kwargs.get('min_cgpa', 7.0),
        min_sgpa=kwargs.get('min_sgpa', 7.0),
        internship_duration=kwargs.get('duration', '6 months'),
        stipend_range=kwargs.get('stipend_range', '15,000 - 20,000'),
        is_active=True,
        vtu_approved=True,
    )
    c.set_technical_skills(kwargs.get('technical_skills', ['Python', 'AWS', 'React']))
    c.set_programming_languages(kwargs.get('programming_languages', ['Python', 'JavaScript']))
    c.set_non_technical_skills(kwargs.get('non_technical_skills', ['Communication']))
    return c


class TestAIEngines(unittest.TestCase):
    def test_skill_normalization_and_stipend_parsing(self):
        self.assertEqual(normalize_skill('ReactJS'), 'react')
        self.assertEqual(normalize_skill('  CPP '), 'c++')
        self.assertEqual(normalize_skill('ML'), 'machine learning')
        self.assertEqual(parse_stipend_min('15,000 - 20,000'), 15000)
        self.assertEqual(parse_stipend_min('50k'), 50000)

    def test_standard_engine_case_and_alias_matching(self):
        engine = SkillZenAI()
        comp = _make_company(
            id=1,
            name='Infosys',
            min_cgpa=7.0,
            technical_skills=['React', 'AWS', 'Node.js'],
            programming_languages=['C++', 'Python'],
            non_technical_skills=['Communication'],
        )
        student = {
            'cgpa': 8.0,
            'sgpa': 8.0,
            'technical_skills': ['reactjs', 'amazon web services', 'nodejs'],
            'programming_languages': ['cpp', 'python'],
            'non_technical_skills': ['communication'],
        }
        recs = engine.recommend_companies(student, [comp], learning_path_skills={'aws'})
        self.assertEqual(len(recs), 1)
        self.assertTrue(recs[0]['eligible'])
        self.assertEqual(recs[0]['scores']['technical_skills_score'], 100.0)
        self.assertEqual(recs[0]['scores']['programming_languages_score'], 100.0)
        self.assertEqual(recs[0]['scores']['total_score'], 94.0)

    def test_advanced_engine_tfidf_similarity_nonzero(self):
        ai = AdvancedAI(use_bert=False)
        sim = ai.calculate_semantic_similarity(
            ['Python', 'ReactJS', 'Docker'],
            ['python', 'React', 'Kubernetes'],
        )
        self.assertGreater(sim, 0.0)
        self.assertLessEqual(sim, 100.0)

    def test_advanced_engine_filtering_and_learning_path_links(self):
        ai = AdvancedAI(use_bert=False)
        c1 = _make_company(
            id=1,
            name='LowStipendCo',
            location='Mysore',
            min_cgpa=6.0,
            min_sgpa=6.0,
            stipend_range='8,000 - 10,000',
            technical_skills=['Python', 'SQL'],
            programming_languages=['Python'],
        )
        c2 = _make_company(
            id=2,
            name='HighBarCo',
            location='Bangalore',
            min_cgpa=9.0,
            min_sgpa=9.0,
            stipend_range='40,000 - 50,000',
            technical_skills=['Python', 'AWS', 'Docker'],
            programming_languages=['Python'],
        )
        c3 = _make_company(
            id=3,
            name='IdealBangCo',
            location='Bangalore',
            min_cgpa=7.0,
            min_sgpa=7.0,
            stipend_range='25,000 - 30,000',
            technical_skills=['Python', 'AWS'],
            programming_languages=['Python'],
        )
        student = {
            'cgpa': 7.5,
            'sgpa': 7.5,
            'technical_skills': ['Python'],
            'programming_languages': ['Python'],
            'non_technical_skills': ['Communication'],
        }

        all_recs = ai.recommend_with_advanced_ai(
            student, [c1, c2, c3], learning_path_skills={'aws', 'docker'}
        )
        # Eligible companies come before ineligible HighBarCo by default
        self.assertEqual(all_recs[-1]['company']['name'], 'HighBarCo')
        self.assertFalse(all_recs[-1]['eligible'])
        self.assertGreater(all_recs[0]['scores']['semantic_similarity'], 0.0)

        # Eligible-only + location + stipend filters
        filtered = ai.recommend_with_advanced_ai(
            student,
            [c1, c2, c3],
            filters={'eligible_only': True, 'location': 'Bangalore', 'min_stipend': 20000},
            learning_path_skills={'aws'},
        )
        self.assertEqual([r['company']['name'] for r in filtered], ['IdealBangCo'])
        aws_actions = [
            a for a in filtered[0]['gap_analysis']['priority_actions'] if a['skill'] == 'AWS'
        ]
        self.assertTrue(aws_actions and aws_actions[0]['has_learning_path'])


if __name__ == '__main__':
    unittest.main()
