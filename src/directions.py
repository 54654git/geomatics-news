"""Study topics shared by scoring and the digest."""
import re

MONITOR = '天空地海网与海洋综合监测'
CHART = 'S-100 数字海道测量标准'
ROBOT = '无人海洋测量与自主航行'
SHALLOW = '浅水水深反演与近岸遥感'
STUDENT = '本科生科研机会与项目入口'
GUIDE = {
    MONITOR: '比较卫星、岸站和船测数据的时空分辨率。',
    CHART: '记录产品编号和用途，区分软件应用与标准发布。',
    ROBOT: '分别找出平台、测量载荷、定位方式和独立精度验证。',
    SHALLOW: '核对影像、参考水深、潮位基准和独立验证误差。',
    STUDENT: '核对年级、校内截止时间和报名入口。',
}


def topics(title, lead):
    text = title + ' ' + lead[:800]
    def match(pattern):
        return re.search(pattern, text, re.I)
    labels = []
    if match(r'海洋综合监测|海洋监测网|海岸带监测|海岛监测|integrated ocean (monitoring|observing)|ocean observing system') or (
        match(r'海洋|近岸|海岸|海岛|海域|coastal|marine|ocean') and
        match(r'天空地海|多源(数据)?融合|立体监测|协同观测|多平台监测|multi[- ]source monitoring|sensor fusion')):
        labels.append(MONITOR)
    if match(r'(?<![a-z0-9])s[-‐‑– ]?(?:100|101|102|104|111|124|98|164)(?![a-z0-9])') and match(r'海图|海道|水深|水位|水流|航行|海事|标准|规范|chart|hydrograph|ecdis|iho|navigation|bathymetr|maritime|viewer|s-100 transition'):
        labels.append(CHART)
    if match(r'无人(测量|测绘|水面)?[船艇]|水下机器人|自主水下航行器|无人潜器|(?<![a-z])(?:auv|usv|uuv|rov)s?(?![a-z])|(?:autonomous|uncrewed|unmanned) (?:surface |underwater |survey )?(?:vessel|vehicle|ship|boat)|自主航行|mass code') and match(r'海|测深|测量|测绘|水下|水面|航行|survey|seafloor|seabed|ocean|marine|maritime|underwater|hydrograph|bathymetr|navigation|sonar'):
        labels.append(ROBOT)
    if match(r'水深反演|卫星测深|光学测深|无人机测深|激光雷达测深|近岸遥感|coastal remote sensing|satellite[- ]derived bathymetry|bathymetric lidar') or (
        match(r'水深|浅水|近岸|海岸带|bathymetr|water depth|nearshore|coastal') and
        match(r'遥感|多光谱|卫星影像|sentinel[- ]?2|landsat|multispectral|satellite imagery|remote sensing|uav photos')):
        labels.append(SHALLOW)
    return labels


def campus_kind(title, body):
    if not re.search('大创|创新创业训练|创新训练|科研助理|实验室|课题组|暑期学校|挑战杯|竞赛|大赛|本科生科研|科研训练', title):
        return None
    if re.search('公示|获奖|落幕|喜报|名单|闭幕|圆满|成功举办|决赛回顾|结题|表彰|研究生专属|仅限研究生', title):
        return '回顾'
    if re.search('报名|招募|申报|招新|征集|选拔通知|招收|申请通知', title) and re.search('本科生|本科学生|大学生|大一|全校学生|在校学生|本专科|大创', title+' '+body[:1500]):
        return '机会'
    return '回顾' if re.search('举办|举行|开展|大赛|竞赛|挑战杯|招募|报名|申报|招新', title) else None
