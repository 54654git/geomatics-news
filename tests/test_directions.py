import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import directions as d, geomatics_news as g
from src.periods import report_period


class DirectionTests(unittest.TestCase):
    def test_four_technical_topics(self):
        for title, key in [('卫星与岸站多源数据融合用于海岸带监测', d.MONITOR),
                           ('S-102 bathymetric products in ECDIS', d.CHART),
                           ('USVs to chart the seafloor', d.ROBOT),
                           ('Sentinel-2 nearshore mapping', d.SHALLOW)]:
            self.assertIn(key, d.topics(title, ''))

    def test_reject_incidental_terms(self):
        for title in ['Sentinel-2 forest mapping', '多源数据融合用于道路交通', '海洋治理 improvement', 'S-1000 chart']:
            self.assertFalse(d.topics(title, ''))

    def test_syndicated_nor_product_order_is_one_event(self):
        hydro = {'title':'NOR becomes first rental company to add SeaBat T51-S to its fleet', 'url':'https://hydro.example/one', 'published_at':'2026-12-11T11:00:00+00:00', 'content':'NOR has ordered five systems.'}
        google = {'title':'NOR Orders Five SeaBat T51-S Multibeam Echosounders for Subsea Survey Fleet', 'url':'https://news.google.com/two', 'published_at':'2026-12-10T14:00:00+00:00', 'content':'NOR has ordered five systems.'}
        self.assertTrue(__import__('src.editorial', fromlist=['same_event']).same_event(hydro,google))

    def test_campus_notice_is_separate_from_completed_contest(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g, 'ACTIVE_PERIOD', report_period(week_of='2026-12-14')):
            root = Path(tmp)
            db = root/'news.db'
            conn = g.init_db(db)
            source = next(s for s in g.load_sources(g.DEFAULT_CONFIG) if s['id']=='sdust_geomatics')
            titles = ['关于大学生创新创业训练计划项目申报的通知', '山东科技大学举办第二届“华测导航杯”智能测绘大赛', '无人测量船开展海底测深']
            for i, title in enumerate(titles):
                self.assertTrue(g.required_match(source, title))
                a = g.Article(source['id'], '学院', title, f'https://gc.sdust.edu.cn/{i}', '2026-12-08T08:00:00+00:00', '', (title+'。')*30, [])
                g.save_articles(conn, [g.score_article(a)])
            conn.close()
            report = g.make_report(db, root, 8, 15, False, g.DEFAULT_CONFIG).read_text('utf8')
            h = json.loads((root/'health.json').read_text('utf8'))
            self.assertEqual(h['selected'], 1)
            self.assertEqual(h['directions'][d.STUDENT], 1)
            self.assertEqual(h['directions'][d.ROBOT], 1)
            self.assertNotIn(titles[1], report)
            self.assertIn(titles[0], report.split('## 本周怎么读')[0])
