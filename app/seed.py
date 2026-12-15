"""演示数据 v2：对齐「一木乐业」真实车间（34 台设备 / 32 名人员 / 多品种小批量）。

数据来源：调研报告附录 A（设备清单 YM2612 版）与附录 B（人员技能清单），
编号采用真实设备编号（YM-SC-CNC03、YM-SC-L05 …）。生产编号按「表号规」占位生成
（企业编码规则文档尚未交付，正式版需替换为真实规则）。

能力矩阵与看管比采用调研「建议默认值」：
- 三轴工序首选三轴，产能不足时四轴/五轴补位；五轴仅高级人员、无补位；
- 一人多机看管比：五轴高级铣工 1 台/人、其余铣工 2、车工 2、钳工/普工/质检 3。
"""

from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from . import models


def _dt(days: int, hour: int = 18) -> datetime:
    base = datetime.now().replace(hour=hour, minute=0, second=0, microsecond=0)
    return base + timedelta(days=days)


# ---------------------------------------------------------------- 产品与工艺路线
# 产品：图号、名称、材料、公差(μm)、族、图号
PRODUCTS = [
    dict(code="HT-01", name="航空壳体", material="2A12-T4 铝合金", tolerance_um=20, family="航空", drawing_no="HT-01-A0"),
    dict(code="HT-02", name="长桁梁", material="7075-T6 铝合金", tolerance_um=30, family="航空", drawing_no="HT-02-A0"),
    dict(code="HT-03", name="精密轴", material="316L 不锈钢", tolerance_um=10, family="轴类", drawing_no="HT-03-A0"),
    dict(code="HT-04", name="车铣复合阀体", material="TC4 钛合金", tolerance_um=8, family="航空", drawing_no="HT-04-A0"),
    dict(code="HT-05", name="五轴叶轮", material="TC4 钛合金", tolerance_um=5, family="航空", drawing_no="HT-05-A0"),
    dict(code="HT-06", name="龙门结构件", material="45# 钢", tolerance_um=50, family="结构", drawing_no="HT-06-A0"),
]

# (产品, 序号, 工序名, 工序类型, 单件工时, 换型, 首件, 最低技能, 设备类型, 最低精度, 外协)
ROUTINGS = [
    ("HT-01", 1, "三轴粗铣外形", "mill3", 2.0, 120, 60, 2, "mill3", 2, False),
    ("HT-01", 2, "四轴精铣型腔", "mill4", 2.5, 120, 60, 2, "mill4", 2, False),
    ("HT-01", 3, "钳工去工艺台", "bench", 0.5, 20, 0, 1, "bench", 1, False),
    ("HT-01", 4, "终检", "inspect", 0.3, 10, 0, 2, "inspect", 1, False),
    ("HT-02", 1, "长桁铣型面", "stringer", 3.0, 120, 60, 2, "stringer", 2, False),
    ("HT-02", 2, "钳工修整", "bench", 0.5, 20, 0, 1, "bench", 1, False),
    ("HT-02", 3, "终检", "inspect", 0.3, 10, 0, 2, "inspect", 1, False),
    ("HT-03", 1, "下料", "saw", 0.3, 15, 0, 1, "saw", 1, False),
    ("HT-03", 2, "数控车", "turn", 1.5, 120, 60, 2, "turn", 2, False),
    ("HT-03", 3, "外圆磨", "grind", 0.8, 45, 60, 2, "grind", 3, False),
    ("HT-03", 4, "终检", "inspect", 0.2, 10, 0, 2, "inspect", 1, False),
    ("HT-04", 1, "车铣复合加工", "millturn", 2.0, 120, 60, 3, "millturn", 3, False),
    ("HT-04", 2, "钳工去毛刺", "bench", 0.4, 20, 0, 1, "bench", 1, False),
    ("HT-04", 3, "终检", "inspect", 0.3, 10, 0, 3, "inspect", 1, False),
    ("HT-05", 1, "五轴铣叶形", "mill5", 3.0, 120, 60, 3, "mill5", 3, False),
    ("HT-05", 2, "钳工抛光", "bench", 0.5, 20, 0, 1, "bench", 1, False),
    ("HT-05", 3, "终检", "inspect", 0.4, 10, 0, 3, "inspect", 1, False),
    ("HT-06", 1, "龙门粗精铣", "gantry", 2.5, 120, 60, 2, "gantry", 2, False),
    ("HT-06", 2, "钳工钻孔攻丝", "bench", 0.6, 30, 0, 1, "bench", 1, False),
    ("HT-06", 3, "终检", "inspect", 0.3, 10, 0, 2, "inspect", 1, False),
]

# ---------------------------------------------------------------- 设备（34 台 + 1 质检工位）
# code, name, machine_type, axis_type, workshop, brand, model, travel, rpm, accuracy, precision, capabilities
MACHINES = [
    # 精工车间 9 台
    dict(code="YM-SC-CNC03", name="加工中心 CNC03", machine_type="mill3", axis_type="三轴", workshop="精工",
         brand="FANUC", model="a-D14MiA", travel="500×400", spindle_rpm="10000", accuracy="0.005",
         precision_grade=2, capabilities={"mill3": 1}),
    dict(code="YM-SC-CNC06", name="加工中心 CNC06", machine_type="mill3", axis_type="三轴", workshop="精工",
         brand="精力", model="V8", travel="800×500", spindle_rpm="10000", accuracy="0.005",
         precision_grade=2, capabilities={"mill3": 1}),
    dict(code="YM-SC-CNC08", name="加工中心 CNC08", machine_type="mill3", axis_type="三轴", workshop="精工",
         brand="精力", model="V8", travel="800×500", spindle_rpm="10000", accuracy="0.005",
         precision_grade=2, capabilities={"mill3": 1}),
    dict(code="YM-SC-CNC01", name="四轴加工中心 CNC01", machine_type="mill4", axis_type="四轴", workshop="精工",
         brand="KEMATE", model="GMT400II-4", travel="500×400", spindle_rpm="15000", accuracy="0.005",
         precision_grade=3, capabilities={"mill4": 1, "mill3": 2}),
    dict(code="YM-SC-CNC10", name="四轴加工中心 CNC10", machine_type="mill4", axis_type="四轴", workshop="精工",
         brand="精力", model="1160-4", travel="1100×600", spindle_rpm="10000", accuracy="0.005",
         precision_grade=3, capabilities={"mill4": 1, "mill3": 2}),
    dict(code="YM-SC-CNC16", name="四轴加工中心 CNC16", machine_type="mill4", axis_type="四轴", workshop="精工",
         brand="精力", model="1160-4", travel="1100×600", spindle_rpm="10000", accuracy="0.005",
         precision_grade=3, capabilities={"mill4": 1, "mill3": 2}),
    dict(code="YM-SC-CNC02", name="五轴加工中心 CNC02", machine_type="mill5", axis_type="五轴", workshop="精工",
         brand="精力", model="T5-5", travel="500×400", spindle_rpm="20000", accuracy="0.005",
         precision_grade=3, capabilities={"mill5": 1, "mill4": 2, "mill3": 2}),
    dict(code="YM-SC-CNC07", name="五轴加工中心 CNC07", machine_type="mill5", axis_type="五轴", workshop="精工",
         brand="精力", model="V8-5", travel="800×500×200", spindle_rpm="15000", accuracy="0.005",
         precision_grade=3, capabilities={"mill5": 1, "mill4": 2, "mill3": 2}),
    dict(code="YM-SC-CNC18", name="五轴加工中心 CNC18", machine_type="mill5", axis_type="五轴", workshop="精工",
         brand="大金", model="V1680-5", travel="1600×800×1100", spindle_rpm="10000", accuracy="0.005",
         precision_grade=3, capabilities={"mill5": 1, "mill4": 2, "mill3": 2}),
    # 空天装备车间 9 台
    dict(code="YM-SC-CNC05", name="加工中心 CNC05", machine_type="mill3", axis_type="三轴", workshop="空天",
         brand="KAIBO", model="FH-1160L", travel="1100×600", spindle_rpm="15000", accuracy="0.005",
         precision_grade=2, capabilities={"mill3": 1}),
    dict(code="YM-SC-CNC17", name="加工中心 CNC17", machine_type="mill3", axis_type="三轴", workshop="空天",
         brand="精力", model="1680", travel="1600×800", spindle_rpm="10000", accuracy="0.005",
         precision_grade=2, capabilities={"mill3": 1}),
    dict(code="YM-SC-CNC04", name="加工中心 CNC04", machine_type="mill3", axis_type="三轴", workshop="空天",
         brand="KAIBO", model="DC6060B", travel="600×600", spindle_rpm="20000", accuracy="0.005",
         precision_grade=2, capabilities={"mill3": 1}),
    dict(code="YM-SC-CNC11", name="龙门加工中心 CNC11", machine_type="gantry", axis_type="龙门", workshop="空天",
         brand="maco", model="DV3016", travel="3100×1600×800", spindle_rpm="8000", accuracy="—",
         precision_grade=2, capabilities={"gantry": 1, "stringer": 2, "mill3": 2}),
    dict(code="YM-SC-CNC09", name="长桁加工中心 CNC09", machine_type="stringer", axis_type="长桁", workshop="空天",
         brand="德力", model="HCE-6500", travel="6500×650×650", spindle_rpm="12000", accuracy="0.02",
         precision_grade=2, capabilities={"stringer": 1}),
    dict(code="YM-SC-CNC14", name="长桁加工中心 CNC14", machine_type="stringer", axis_type="长桁", workshop="空天",
         brand="德力", model="HCD-660", travel="6600×560×650", spindle_rpm="8000", accuracy="0.02",
         precision_grade=2, capabilities={"stringer": 1}),
    dict(code="YM-SC-CNC15", name="长桁加工中心 CNC15", machine_type="stringer", axis_type="长桁", workshop="空天",
         brand="德力", model="HB-660", travel="6600×650×650", spindle_rpm="12000", accuracy="0.02",
         precision_grade=2, capabilities={"stringer": 1}),
    dict(code="YM-SC-CNC12", name="重切加工中心 CNC12", machine_type="heavy", axis_type="重切", workshop="空天",
         brand="艾格玛", model="115", travel="1100×500", spindle_rpm="8000", accuracy="0.05",
         precision_grade=1, capabilities={"heavy": 1}),
    dict(code="YM-SC-CNC13", name="重切加工中心 CNC13", machine_type="heavy", axis_type="重切", workshop="空天",
         brand="协鸿", model="115", travel="1100×500", spindle_rpm="6000", accuracy="0.05",
         precision_grade=1, capabilities={"heavy": 1}),
    # 车铣恒温车间 9 台
    dict(code="YM-SC-L05", name="车铣复合 L05", machine_type="millturn", axis_type="车铣复合", workshop="车铣",
         brand="MINGTAI", model="MTNC-46DY", travel="中心孔通 φ46", spindle_rpm="5000", accuracy="0.005",
         precision_grade=3, capabilities={"millturn": 1, "turn": 2}),
    dict(code="YM-SC-L01", name="车铣复合 L01", machine_type="millturn", axis_type="车铣复合", workshop="车铣",
         brand="MINGTAI", model="MTNC-25DY", travel="中心孔通 φ25", spindle_rpm="5000", accuracy="0.005",
         precision_grade=3, capabilities={"millturn": 1, "turn": 2}),
    dict(code="YM-SC-L07", name="车铣复合 L07", machine_type="millturn", axis_type="车铣复合", workshop="车铣",
         brand="RUIFENG", model="6146WY", travel="中心孔通 φ46", spindle_rpm="5000", accuracy="0.005",
         precision_grade=3, capabilities={"millturn": 1, "turn": 2}),
    dict(code="YM-SC-L08", name="车铣复合 L08", machine_type="millturn", axis_type="车铣复合", workshop="车铣",
         brand="RUIFENG", model="6146WY", travel="中心孔通 φ46", spindle_rpm="5000", accuracy="0.005",
         precision_grade=3, capabilities={"millturn": 1, "turn": 2}),
    dict(code="YM-SC-L02", name="排刀车 L02", machine_type="turn", axis_type="排刀车", workshop="车铣",
         brand="MINGTAI", model="MTNC-25", travel="中心孔通 φ25", spindle_rpm="5000", accuracy="0.005",
         precision_grade=2, capabilities={"turn": 1}),
    dict(code="YM-SC-L03", name="排刀车 L03", machine_type="turn", axis_type="排刀车", workshop="车铣",
         brand="MINGTAI", model="MTNC-25", travel="中心孔通 φ25", spindle_rpm="5000", accuracy="0.005",
         precision_grade=2, capabilities={"turn": 1}),
    dict(code="YM-SC-L04", name="排刀车 L04", machine_type="turn", axis_type="排刀车", workshop="车铣",
         brand="XINDAI", model="NC46", travel="中心孔通 φ46", spindle_rpm="5000", accuracy="0.005",
         precision_grade=2, capabilities={"turn": 1}),
    dict(code="YM-SC-L06", name="排刀车 L06", machine_type="turn", axis_type="排刀车", workshop="车铣",
         brand="西力", model="XKC-30F", travel="中心孔通 φ30", spindle_rpm="5000", accuracy="0.005",
         precision_grade=2, capabilities={"turn": 1}),
    dict(code="YM-SC-L09", name="排刀车 L09", machine_type="turn", axis_type="排刀车", workshop="车铣",
         brand="西力", model="XKC-30F", travel="中心孔通 φ30", spindle_rpm="5000", accuracy="0.005",
         precision_grade=2, capabilities={"turn": 1}),
    # 钳工配套 7 台
    dict(code="YM-SC-HM01", name="精孔珩磨机", machine_type="hone", axis_type="珩磨", workshop="钳工",
         brand="信能", model="HM2000", travel="φ3—φ100", spindle_rpm="2500", accuracy="—",
         precision_grade=3, capabilities={"hone": 1, "grind": 2}),
    dict(code="YM-SC-WXM01", name="无心磨床", machine_type="grind", axis_type="磨床", workshop="钳工",
         brand="无锡一机", model="MT1040A", travel="φ2—φ40", spindle_rpm="—", accuracy="0.002",
         precision_grade=3, capabilities={"grind": 1}),
    dict(code="YM-SC-PM01", name="平面磨床", machine_type="grind", axis_type="磨床", workshop="钳工",
         brand="德实", model="MY250", travel="500×250", spindle_rpm="—", accuracy="0.005",
         precision_grade=3, capabilities={"grind": 1}),
    dict(code="YM-SC-PX01", name="普铣", machine_type="bench", axis_type="普铣", workshop="钳工",
         brand="台宇", model="2#", travel="—", spindle_rpm="—", accuracy="—",
         precision_grade=1, capabilities={"bench": 1, "mill3": 2}),
    dict(code="YM-SC-J01", name="锯床", machine_type="saw", axis_type="锯床", workshop="钳工",
         brand="锯力煌", model="GB4028", travel="—", spindle_rpm="—", accuracy="—",
         precision_grade=1, capabilities={"saw": 1, "bench": 1}),
    dict(code="YM-SC-Z01", name="台钻", machine_type="bench", axis_type="台钻", workshop="钳工",
         brand="星湖", model="ZS4112-A", travel="—", spindle_rpm="—", accuracy="—",
         precision_grade=1, capabilities={"bench": 1}),
    dict(code="YM-SC-G01", name="攻丝机", machine_type="bench", axis_type="攻丝", workshop="钳工",
         brand="西湖", model="SWJ-6B", travel="—", spindle_rpm="—", accuracy="—",
         precision_grade=1, capabilities={"bench": 1}),
    # 质检工位（建模补充：终检由质检员执行，无独立机台台账）
    dict(code="YM-SC-QA01", name="检验台", machine_type="inspect", axis_type="检验台", workshop="质量",
         brand="—", model="—", travel="—", spindle_rpm="—", accuracy="—",
         precision_grade=1, capabilities={"inspect": 1}),
]

# ---------------------------------------------------------------- 人员（32 人）
# code, name, level, workshop, skills, machines_per_person, shift_group, active
WORKERS = [
    # 精工车间 铣工 6
    dict(code="W001", name="李宇", level=3, workshop="精工", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "bench": 2}),
    dict(code="W002", name="曾杰", level=3, workshop="精工", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "bench": 2}),
    dict(code="W003", name="肖志鹏", level=3, workshop="精工", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "bench": 2}),
    dict(code="W004", name="岳像松", level=2, workshop="精工", machines_per_person=2,
         skills={"mill3": 2, "mill4": 2, "bench": 1}),
    dict(code="W005", name="张柏林", level=1, workshop="精工", machines_per_person=2,
         skills={"mill3": 1, "mill4": 1}),
    dict(code="W006", name="何凯吉", level=1, workshop="精工", machines_per_person=2,
         skills={"mill3": 1, "mill4": 1}),
    # 空天装备车间 铣工 6
    dict(code="W007", name="钱旭", level=3, workshop="空天", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "gantry": 3, "stringer": 3, "heavy": 3, "bench": 2}),
    dict(code="W008", name="何鸿飞", level=3, workshop="空天", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "gantry": 3, "stringer": 3, "heavy": 3, "bench": 2}),
    dict(code="W009", name="王小苏", level=3, workshop="空天", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "gantry": 3, "stringer": 3, "heavy": 3, "bench": 2}),
    dict(code="W010", name="曾加林", level=3, workshop="空天", machines_per_person=1,
         skills={"mill3": 3, "mill4": 3, "mill5": 3, "gantry": 3, "stringer": 3, "heavy": 3, "bench": 2}),
    dict(code="W011", name="晏福强", level=2, workshop="空天", machines_per_person=2,
         skills={"mill3": 2, "mill4": 2, "gantry": 2, "stringer": 2, "heavy": 2, "bench": 1}),
    dict(code="W012", name="杨明贤", level=2, workshop="空天", machines_per_person=2,
         skills={"mill3": 2, "mill4": 2, "gantry": 2, "stringer": 2, "heavy": 2, "bench": 1}),
    # 车铣恒温车间 车工 8
    dict(code="W013", name="邓平", level=3, workshop="车铣", machines_per_person=2,
         skills={"turn": 3, "millturn": 3}),
    dict(code="W014", name="杜崇林", level=3, workshop="车铣", machines_per_person=2,
         skills={"turn": 3, "millturn": 3}),
    dict(code="W015", name="张海峰", level=3, workshop="车铣", machines_per_person=2,
         skills={"turn": 3, "millturn": 3}),
    dict(code="W016", name="徐龙", level=3, workshop="车铣", machines_per_person=2,
         skills={"turn": 3, "millturn": 3}),
    dict(code="W017", name="何肇阳", level=2, workshop="车铣", machines_per_person=2,
         skills={"turn": 2, "millturn": 2}),
    dict(code="W018", name="黄赵科", level=2, workshop="车铣", machines_per_person=2,
         skills={"turn": 2, "millturn": 2}),
    dict(code="W019", name="何兵", level=2, workshop="车铣", machines_per_person=2,
         skills={"turn": 2, "millturn": 2}),
    dict(code="W020", name="钟元杰", level=2, workshop="车铣", machines_per_person=2,
         skills={"turn": 2, "millturn": 2}),
    # 车铣恒温车间 普工 3
    dict(code="W021", name="晏福中", level=1, workshop="车铣", machines_per_person=3,
         skills={"bench": 1, "saw": 1}),
    dict(code="W022", name="姚远利", level=1, workshop="车铣", machines_per_person=3,
         skills={"bench": 1, "saw": 1}),
    dict(code="W023", name="罗崇英", level=1, workshop="车铣", machines_per_person=3,
         skills={"bench": 1, "saw": 1}),
    # 技术（非一线操作，不参与排产）
    dict(code="W024", name="冯中伟", level=3, workshop="技术", machines_per_person=0,
         skills={}, active=False),
    dict(code="W025", name="杨生洪", level=2, workshop="技术", machines_per_person=0,
         skills={}, active=False),
    dict(code="W026", name="王丝", level=1, workshop="技术", machines_per_person=0,
         skills={}, active=False),
    # 质量部 质检员 3
    dict(code="W027", name="王颖", level=3, workshop="质量", machines_per_person=3,
         skills={"inspect": 3}),
    dict(code="W028", name="罗杨", level=2, workshop="质量", machines_per_person=3,
         skills={"inspect": 2}),
    dict(code="W029", name="雷雨林", level=2, workshop="质量", machines_per_person=3,
         skills={"inspect": 2}),
    # 钳工 3
    dict(code="W030", name="成英", level=3, workshop="钳工", machines_per_person=3,
         skills={"bench": 3, "saw": 3, "hone": 3, "grind": 3}),
    dict(code="W031", name="冯巧娟", level=2, workshop="钳工", machines_per_person=3,
         skills={"bench": 2, "saw": 2, "hone": 2, "grind": 2}),
    dict(code="W032", name="杨丹", level=2, workshop="钳工", machines_per_person=3,
         skills={"bench": 2, "saw": 2, "hone": 2, "grind": 2}),
]

# ---------------------------------------------------------------- 订单（生产编号）
# 生产编号, 客户订单号, 产品, 数量, 要求交期(天), 优先级, 客户, 内部承诺偏移(天), 齐套(天)
ORDERS = [
    ("YM2512-0001", "PO-C04-001", "HT-05", 12, 3, 3, "成都航发", 2, 0),
    ("YM2512-0002", "PO-C04-001", "HT-05", 8, 3, 3, "成都航发", 2, 0),
    ("YM2512-0003", "PO-C09-012", "HT-01", 40, 4, 2, "绵阳海拓", 3, 0),
    ("YM2512-0004", "PO-C09-013", "HT-02", 20, 5, 2, "绵阳海拓", 3, 1),
    ("YM2512-0005", "PO-C03-031", "HT-04", 15, 5, 3, "德阳重装", 2, 0),
    ("YM2512-0006", "PO-C03-032", "HT-03", 60, 6, 2, "德阳重装", 3, 1),
    ("YM2512-0007", "PO-C04-002", "HT-01", 30, 6, 2, "成都航发", 4, 1),
    ("YM2512-0008", "PO-C09-014", "HT-06", 10, 7, 1, "绵阳海拓", 3, 2),
    ("YM2512-0009", "PO-C03-033", "HT-03", 80, 8, 1, "重庆精传", 3, 2),
    ("YM2512-0010", "PO-C04-003", "HT-05", 6, 8, 3, "成都航发", 3, 2),
    ("YM2512-0011", "PO-C09-015", "HT-02", 25, 9, 2, "绵阳海拓", 4, 2),
    ("YM2512-0012", "PO-C03-034", "HT-04", 18, 10, 2, "德阳重装", 4, 3),
    ("YM2512-0013", "PO-C04-004", "HT-06", 12, 10, 1, "成都航发", 3, 3),
    ("YM2512-0014", "PO-C09-016", "HT-01", 50, 11, 1, "成都力源", 4, 3),
    ("YM2512-0015", "PO-C03-035", "HT-03", 45, 12, 1, "重庆精传", 4, 4),
]


def seed_if_empty(db: Session) -> bool:
    if db.query(models.Product).count() > 0:
        return False
    seed(db)
    return True


def seed(db: Session) -> None:
    products = {}
    for item in PRODUCTS:
        products[item["code"]] = models.Product(**item)
        db.add(products[item["code"]])
    db.flush()

    for code, seq, name, ptype, std, setup, first, level, mtype, precision, out in ROUTINGS:
        db.add(
            models.Routing(
                product_id=products[code].id, seq=seq, name=name, process_type=ptype,
                std_minutes=std, setup_minutes=setup, first_article_minutes=first,
                required_level=level, machine_type=mtype, min_precision=precision,
                is_outsourced=out,
            )
        )

    for item in MACHINES:
        db.add(models.Machine(**item))
    for item in WORKERS:
        db.add(models.Worker(**item))

    for production_no, customer_order, product_code, qty, days, priority, customer, slack, release in ORDERS:
        due = _dt(days)
        db.add(
            models.Order(
                code=production_no,
                customer_order_no=customer_order,
                product_id=products[product_code].id,
                part_no=product_code,
                drawing_no=products[product_code].drawing_no,
                qty=qty,
                due_date=due,
                planned_due_date=due + timedelta(days=slack),
                material_ready_at=_dt(release, hour=8),
                priority=priority,
                release_at=_dt(release, hour=8),
                customer=customer,
                status="open",
                wip_status="待加工",
            )
        )
    db.commit()


def reset(db: Session) -> None:
    for table in (
        models.ProgressReport,
        models.Assignment,
        models.ScheduleVersion,
        models.EventLog,
        models.Order,
        models.Worker,
        models.Machine,
        models.Routing,
        models.Product,
    ):
        db.query(table).delete()
    db.commit()
    seed(db)
