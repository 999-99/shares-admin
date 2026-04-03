"""Seed script to populate database with mock data including users, roles, and NAV history."""
import asyncio
import uuid
import random
import math
from datetime import date, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import engine, async_session, Base
from app.models.product import Product
from app.models.customer import Customer
from app.models.holding import Holding
from app.models.follow_up import FollowUp
from app.models.nav_history import NavHistory
from app.models.user import User, Role
from app.auth_utils import hash_password

PRODUCTS_DATA = [
    {
        "name": "稳健增长一号",
        "code": "FND001",
        "type": "bond",
        "status": "open",
        "nav": 1.0523,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 3, 15),
        "inception_size": 50000,
        "current_size": 62000,
        "fund_manager": "王明",
        "risk_level": "R2",
        "management_fee": 0.005,
        "description": "以国债、金融债为主要投资标的，追求稳定收益，适合风险偏好较低的投资者。",
    },
    {
        "name": "科技先锋混合",
        "code": "FND002",
        "type": "hybrid",
        "status": "open",
        "nav": 1.3847,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2022, 6, 1),
        "inception_size": 30000,
        "current_size": 45000,
        "fund_manager": "李芳",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "重点投资科技板块，包括半导体、人工智能、新能源等高成长领域。",
    },
    {
        "name": "价值精选股票",
        "code": "FND003",
        "type": "stock",
        "status": "open",
        "nav": 0.9215,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2024, 1, 10),
        "inception_size": 20000,
        "current_size": 18500,
        "fund_manager": "张伟",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "深度价值投资策略，精选低估值高分红蓝筹股，长期持有获取超额收益。",
    },
    {
        "name": "货币增益宝",
        "code": "FND004",
        "type": "money_market",
        "status": "open",
        "nav": 1.0,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2021, 9, 1),
        "inception_size": 100000,
        "current_size": 150000,
        "fund_manager": "陈静",
        "risk_level": "R1",
        "management_fee": 0.003,
        "description": "投资于短期货币工具，流动性强、风险极低，适合闲置资金管理。",
    },
    {
        "name": "沪深300指数增强",
        "code": "FND005",
        "type": "index",
        "status": "open",
        "nav": 1.1562,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 7, 20),
        "inception_size": 40000,
        "current_size": 55000,
        "fund_manager": "刘强",
        "risk_level": "R3",
        "management_fee": 0.01,
        "description": "跟踪沪深300指数，通过量化策略增强收益，力争超越基准。",
    },
    {
        "name": "全球配置QDII",
        "code": "FND006",
        "type": "qdii",
        "status": "open",
        "nav": 1.2103,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2022, 11, 15),
        "inception_size": 25000,
        "current_size": 32000,
        "fund_manager": "赵磊",
        "risk_level": "R3",
        "management_fee": 0.016,
        "description": "投资全球优质资产，分散单一市场风险，实现全球化资产配置。",
    },
    {
        "name": "新能源产业股票",
        "code": "FND007",
        "type": "stock",
        "status": "raising",
        "nav": 1.0,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2026, 4, 15),
        "inception_size": 0,
        "current_size": 0,
        "fund_manager": "李芳",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "聚焦光伏、锂电、风电等新能源产业链，分享绿色经济发展红利。",
    },
    {
        "name": "信用债精选",
        "code": "FND008",
        "type": "bond",
        "status": "open",
        "nav": 1.0312,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2024, 5, 1),
        "inception_size": 35000,
        "current_size": 38000,
        "fund_manager": "王明",
        "risk_level": "R2",
        "management_fee": 0.006,
        "description": "精选高评级信用债，通过信用分析获取超额利差收益。",
    },
    {
        "name": "医药健康混合",
        "code": "FND009",
        "type": "hybrid",
        "status": "closed",
        "nav": 1.1890,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 2, 28),
        "inception_size": 28000,
        "current_size": 33000,
        "fund_manager": "张伟",
        "risk_level": "R3",
        "management_fee": 0.015,
        "description": "重点配置医药生物、医疗器械、创新药等健康产业优质标的。",
    },
    {
        "name": "消费升级一号",
        "code": "FND010",
        "type": "stock",
        "status": "liquidated",
        "nav": 0.7521,
        "nav_date": date(2025, 12, 31),
        "inception_date": date(2022, 3, 1),
        "inception_size": 15000,
        "current_size": 0,
        "fund_manager": "刘强",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "投资大消费板块，因市场环境变化已完成清盘。",
    },
    {
        "name": "中证500指数增强",
        "code": "FND011",
        "type": "index",
        "status": "open",
        "nav": 1.0874,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 11, 1),
        "inception_size": 35000,
        "current_size": 42000,
        "fund_manager": "刘强",
        "risk_level": "R3",
        "management_fee": 0.01,
        "description": "跟踪中证500指数，量化多因子增强策略，捕捉中小盘超额收益。",
    },
    {
        "name": "红利优选股票",
        "code": "FND012",
        "type": "stock",
        "status": "open",
        "nav": 1.2340,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 5, 10),
        "inception_size": 25000,
        "current_size": 31000,
        "fund_manager": "张伟",
        "risk_level": "R3",
        "management_fee": 0.012,
        "description": "精选高股息率优质公司，追求长期稳定的分红和资本增值收益。",
    },
    {
        "name": "短债精选A",
        "code": "FND013",
        "type": "bond",
        "status": "open",
        "nav": 1.0187,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2024, 3, 20),
        "inception_size": 60000,
        "current_size": 72000,
        "fund_manager": "陈静",
        "risk_level": "R2",
        "management_fee": 0.004,
        "description": "投资于短久期信用债，兼顾收益与流动性，波动低于中长期债基。",
    },
    {
        "name": "灵活配置混合",
        "code": "FND014",
        "type": "hybrid",
        "status": "open",
        "nav": 1.1456,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2022, 9, 15),
        "inception_size": 22000,
        "current_size": 28000,
        "fund_manager": "李芳",
        "risk_level": "R3",
        "management_fee": 0.015,
        "description": "灵活调整股债配比，在震荡市中进可攻退可守，追求绝对收益。",
    },
    {
        "name": "纳斯达克100 QDII",
        "code": "FND015",
        "type": "qdii",
        "status": "open",
        "nav": 1.4521,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 1, 5),
        "inception_size": 20000,
        "current_size": 38000,
        "fund_manager": "赵磊",
        "risk_level": "R4",
        "management_fee": 0.018,
        "description": "跟踪纳斯达克100指数，一键配置美股科技龙头，分享全球科技红利。",
    },
    {
        "name": "定期开放债券",
        "code": "FND016",
        "type": "bond",
        "status": "closed",
        "nav": 1.0678,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 8, 1),
        "inception_size": 45000,
        "current_size": 48000,
        "fund_manager": "王明",
        "risk_level": "R2",
        "management_fee": 0.005,
        "description": "定期开放运作模式，封闭期内优化杠杆策略，增厚债券组合收益。",
    },
    {
        "name": "半导体主题股票",
        "code": "FND017",
        "type": "stock",
        "status": "open",
        "nav": 1.5213,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 4, 18),
        "inception_size": 18000,
        "current_size": 35000,
        "fund_manager": "李芳",
        "risk_level": "R5",
        "management_fee": 0.015,
        "description": "聚焦半导体设计、制造、封测全产业链，把握国产替代与AI算力需求。",
    },
    {
        "name": "现金管理A",
        "code": "FND018",
        "type": "money_market",
        "status": "open",
        "nav": 1.0,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2022, 1, 10),
        "inception_size": 80000,
        "current_size": 120000,
        "fund_manager": "陈静",
        "risk_level": "R1",
        "management_fee": 0.002,
        "description": "机构级现金管理工具，T+0快赎，适合企业短期资金头寸管理。",
    },
    {
        "name": "中小盘精选混合",
        "code": "FND019",
        "type": "hybrid",
        "status": "raising",
        "nav": 1.0,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2026, 4, 20),
        "inception_size": 0,
        "current_size": 0,
        "fund_manager": "张伟",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "精选市值200亿以下成长性中小盘股票，挖掘被市场忽视的隐形冠军。",
    },
    {
        "name": "港股通优选",
        "code": "FND020",
        "type": "stock",
        "status": "open",
        "nav": 1.0892,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2024, 6, 1),
        "inception_size": 15000,
        "current_size": 22000,
        "fund_manager": "赵磊",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "通过港股通机制投资港股优质标的，布局互联网、消费、医药龙头。",
    },
    {
        "name": "ESG责任投资混合",
        "code": "FND021",
        "type": "hybrid",
        "status": "open",
        "nav": 1.0765,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2024, 2, 15),
        "inception_size": 18000,
        "current_size": 21000,
        "fund_manager": "王明",
        "risk_level": "R3",
        "management_fee": 0.012,
        "description": "基于ESG评级体系筛选标的，投资环境友好、社会责任感强的优质企业。",
    },
    {
        "name": "智能制造主题股票",
        "code": "FND022",
        "type": "stock",
        "status": "open",
        "nav": 1.1734,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 10, 8),
        "inception_size": 16000,
        "current_size": 24000,
        "fund_manager": "刘强",
        "risk_level": "R4",
        "management_fee": 0.015,
        "description": "布局工业机器人、工业互联网、智能装备等先进制造领域。",
    },
    {
        "name": "可转债增强",
        "code": "FND023",
        "type": "bond",
        "status": "open",
        "nav": 1.0945,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2023, 6, 1),
        "inception_size": 30000,
        "current_size": 36000,
        "fund_manager": "陈静",
        "risk_level": "R3",
        "management_fee": 0.008,
        "description": "以可转债为核心资产，下有债底保护上有股性弹性，攻守兼备。",
    },
    {
        "name": "亚太精选QDII",
        "code": "FND024",
        "type": "qdii",
        "status": "open",
        "nav": 1.1287,
        "nav_date": date(2026, 4, 2),
        "inception_date": date(2024, 1, 15),
        "inception_size": 12000,
        "current_size": 16000,
        "fund_manager": "赵磊",
        "risk_level": "R3",
        "management_fee": 0.016,
        "description": "投资亚太地区（日韩、东南亚、印度）优质上市公司，分散地域风险。",
    },
    {
        "name": "军工安全主题",
        "code": "FND025",
        "type": "stock",
        "status": "liquidated",
        "nav": 0.8134,
        "nav_date": date(2025, 10, 15),
        "inception_date": date(2022, 7, 1),
        "inception_size": 12000,
        "current_size": 0,
        "fund_manager": "刘强",
        "risk_level": "R5",
        "management_fee": 0.015,
        "description": "投资国防军工、信息安全等领域，因规模缩水已清盘。",
    },
]

CUSTOMERS_DATA = [
    {
        "name": "张建国",
        "phone": "13800138001",
        "email": "zjg@example.com",
        "company": "中信证券",
        "title": "投资总监",
        "risk_preference": "aggressive",
        "total_assets": 5000,
        "channel": "银行渠道",
        "sales_person": "孙悦",
        "tags": ["高净值", "VIP"],
    },
    {
        "name": "李美华",
        "phone": "13900139002",
        "email": "lmh@example.com",
        "company": "平安保险",
        "title": "财务经理",
        "risk_preference": "moderate",
        "total_assets": 2000,
        "channel": "直销",
        "sales_person": "孙悦",
        "tags": ["机构客户"],
    },
    {
        "name": "王志远",
        "phone": "13700137003",
        "email": "wzy@example.com",
        "company": "阿里巴巴",
        "title": "技术VP",
        "risk_preference": "aggressive",
        "total_assets": 8000,
        "channel": "券商渠道",
        "sales_person": "周鹏",
        "tags": ["高净值", "科技圈"],
    },
    {
        "name": "陈丽萍",
        "phone": "13600136004",
        "email": "clp@example.com",
        "company": "退休",
        "title": "",
        "risk_preference": "conservative",
        "total_assets": 1500,
        "channel": "银行渠道",
        "sales_person": "孙悦",
        "tags": ["退休客户", "稳健型"],
    },
    {
        "name": "刘洋",
        "phone": "13500135005",
        "email": "ly@example.com",
        "company": "华为技术",
        "title": "产品经理",
        "risk_preference": "moderate",
        "total_assets": 3000,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["年轻客户"],
    },
    {
        "name": "赵敏",
        "phone": "13400134006",
        "email": "zm@example.com",
        "company": "万科地产",
        "title": "人力总监",
        "risk_preference": "moderate",
        "total_assets": 4000,
        "channel": "转介绍",
        "sales_person": "孙悦",
        "tags": ["VIP", "地产圈"],
    },
    {
        "name": "黄磊",
        "phone": "13300133007",
        "email": "hl@example.com",
        "company": "自营企业",
        "title": "董事长",
        "risk_preference": "aggressive",
        "total_assets": 12000,
        "channel": "私行推荐",
        "sales_person": "周鹏",
        "tags": ["超高净值", "VIP", "企业主"],
    },
    {
        "name": "吴静怡",
        "phone": "13200132008",
        "email": "wjy@example.com",
        "company": "北京大学",
        "title": "金融学教授",
        "risk_preference": "moderate",
        "total_assets": 2500,
        "channel": "学术渠道",
        "sales_person": "孙悦",
        "tags": ["学术圈", "专业投资者"],
    },
    {
        "name": "周涛",
        "phone": "13100131009",
        "email": "zt@example.com",
        "company": "腾讯科技",
        "title": "高级工程师",
        "risk_preference": "aggressive",
        "total_assets": 3500,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["科技圈", "年轻客户"],
    },
    {
        "name": "林婉清",
        "phone": "13000130010",
        "email": "lwq@example.com",
        "company": "国泰君安",
        "title": "研究员",
        "risk_preference": "moderate",
        "total_assets": 1800,
        "channel": "券商渠道",
        "sales_person": "孙悦",
        "tags": ["专业投资者"],
    },
    {
        "name": "孙海平",
        "phone": "13800138011",
        "email": "shp@example.com",
        "company": "宝钢集团",
        "title": "财务总监",
        "risk_preference": "conservative",
        "total_assets": 6000,
        "channel": "银行渠道",
        "sales_person": "孙悦",
        "tags": ["机构客户", "VIP"],
    },
    {
        "name": "钱蕊",
        "phone": "13900139012",
        "email": "qr@example.com",
        "company": "字节跳动",
        "title": "运营总监",
        "risk_preference": "aggressive",
        "total_assets": 4500,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["科技圈", "高净值"],
    },
    {
        "name": "冯国庆",
        "phone": "13700137013",
        "email": "fgq@example.com",
        "company": "退休",
        "title": "",
        "risk_preference": "conservative",
        "total_assets": 2200,
        "channel": "银行渠道",
        "sales_person": "孙悦",
        "tags": ["退休客户", "稳健型"],
    },
    {
        "name": "徐婷婷",
        "phone": "13600136014",
        "email": "xtt@example.com",
        "company": "招商银行",
        "title": "客户经理",
        "risk_preference": "moderate",
        "total_assets": 1600,
        "channel": "直销",
        "sales_person": "周鹏",
        "tags": ["金融从业者"],
    },
    {
        "name": "杨帆",
        "phone": "13500135015",
        "email": "yf@example.com",
        "company": "小米科技",
        "title": "架构师",
        "risk_preference": "aggressive",
        "total_assets": 5500,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["科技圈", "年轻客户"],
    },
    {
        "name": "郑晓燕",
        "phone": "13400134016",
        "email": "zxy@example.com",
        "company": "华润置地",
        "title": "投资经理",
        "risk_preference": "moderate",
        "total_assets": 3200,
        "channel": "转介绍",
        "sales_person": "孙悦",
        "tags": ["地产圈"],
    },
    {
        "name": "马云飞",
        "phone": "13300133017",
        "email": "myf@example.com",
        "company": "自营贸易",
        "title": "总经理",
        "risk_preference": "aggressive",
        "total_assets": 9500,
        "channel": "私行推荐",
        "sales_person": "周鹏",
        "tags": ["超高净值", "VIP", "企业主"],
    },
    {
        "name": "许文博",
        "phone": "13200132018",
        "email": "xwb@example.com",
        "company": "清华大学",
        "title": "计算机系教授",
        "risk_preference": "moderate",
        "total_assets": 2800,
        "channel": "学术渠道",
        "sales_person": "孙悦",
        "tags": ["学术圈"],
    },
    {
        "name": "朱丽丽",
        "phone": "13100131019",
        "email": "zll@example.com",
        "company": "美团",
        "title": "产品VP",
        "risk_preference": "moderate",
        "total_assets": 6200,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["高净值", "科技圈"],
    },
    {
        "name": "高志刚",
        "phone": "13000130020",
        "email": "gzg@example.com",
        "company": "海通证券",
        "title": "首席分析师",
        "risk_preference": "aggressive",
        "total_assets": 4200,
        "channel": "券商渠道",
        "sales_person": "孙悦",
        "tags": ["专业投资者", "金融从业者"],
    },
    {
        "name": "吕秀英",
        "phone": "13800138021",
        "email": "lxy@example.com",
        "company": "退休",
        "title": "",
        "risk_preference": "conservative",
        "total_assets": 1000,
        "channel": "银行渠道",
        "sales_person": "孙悦",
        "tags": ["退休客户"],
    },
    {
        "name": "谢文杰",
        "phone": "13900139022",
        "email": "xwj@example.com",
        "company": "比亚迪",
        "title": "供应链总监",
        "risk_preference": "moderate",
        "total_assets": 3800,
        "channel": "直销",
        "sales_person": "周鹏",
        "tags": ["制造业"],
    },
    {
        "name": "韩冰",
        "phone": "13700137023",
        "email": "hb@example.com",
        "company": "蚂蚁集团",
        "title": "风控总监",
        "risk_preference": "conservative",
        "total_assets": 7000,
        "channel": "私行推荐",
        "sales_person": "孙悦",
        "tags": ["高净值", "金融从业者"],
    },
    {
        "name": "田甜",
        "phone": "13600136024",
        "email": "tt@example.com",
        "company": "网易",
        "title": "游戏制作人",
        "risk_preference": "aggressive",
        "total_assets": 4800,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["科技圈", "年轻客户"],
    },
    {
        "name": "方明远",
        "phone": "13500135025",
        "email": "fmy@example.com",
        "company": "碧桂园",
        "title": "区域总经理",
        "risk_preference": "moderate",
        "total_assets": 5800,
        "channel": "转介绍",
        "sales_person": "孙悦",
        "tags": ["高净值", "地产圈"],
    },
    {
        "name": "曹睿",
        "phone": "13400134026",
        "email": "cr@example.com",
        "company": "京东集团",
        "title": "数据分析师",
        "risk_preference": "moderate",
        "total_assets": 1200,
        "channel": "线上获客",
        "sales_person": "周鹏",
        "tags": ["年轻客户"],
    },
    {
        "name": "邓丽君",
        "phone": "13300133027",
        "email": "dlj@example.com",
        "company": "协和医院",
        "title": "主任医师",
        "risk_preference": "conservative",
        "total_assets": 3500,
        "channel": "转介绍",
        "sales_person": "孙悦",
        "tags": ["医疗圈"],
    },
    {
        "name": "潘伟",
        "phone": "13200132028",
        "email": "pw@example.com",
        "company": "自营企业",
        "title": "创始人",
        "risk_preference": "aggressive",
        "total_assets": 15000,
        "channel": "私行推荐",
        "sales_person": "周鹏",
        "tags": ["超高净值", "VIP", "企业主"],
    },
    {
        "name": "叶倩",
        "phone": "13100131029",
        "email": "yq@example.com",
        "company": "中金公司",
        "title": "投行经理",
        "risk_preference": "aggressive",
        "total_assets": 3600,
        "channel": "券商渠道",
        "sales_person": "周鹏",
        "tags": ["金融从业者", "专业投资者"],
    },
    {
        "name": "沈佳琪",
        "phone": "13000130030",
        "email": "sjq@example.com",
        "company": "汇添富基金",
        "title": "基金经理助理",
        "risk_preference": "moderate",
        "total_assets": 2400,
        "channel": "直销",
        "sales_person": "孙悦",
        "tags": ["金融从业者", "专业投资者"],
    },
]


def generate_nav_history(product_data: dict, product_id: str) -> list[NavHistory]:
    """Generate 18 months of realistic NAV history for a product."""
    current_nav = product_data["nav"]
    product_type = product_data["type"]
    status = product_data["status"]

    volatility_map = {
        "bond": 0.003,
        "money_market": 0.0005,
        "hybrid": 0.015,
        "stock": 0.025,
        "index": 0.018,
        "qdii": 0.012,
    }
    drift_map = {
        "bond": 0.002,
        "money_market": 0.0002,
        "hybrid": 0.005,
        "stock": -0.003 if current_nav < 1.0 else 0.008,
        "index": 0.004,
        "qdii": 0.005,
    }

    volatility = volatility_map.get(product_type, 0.01)
    drift = drift_map.get(product_type, 0.003)

    if status in ("raising", "liquidated"):
        return []

    records = []
    today = date.today()
    nav = current_nav

    nav_values = [nav]
    for _ in range(17):
        change = random.gauss(drift, volatility)
        nav = nav / (1 + change)
        nav_values.append(max(nav, 0.5))

    nav_values.reverse()

    for i, nav_val in enumerate(nav_values):
        record_date = today - timedelta(days=(17 - i) * 30)
        mid_date = record_date + timedelta(days=15)

        records.append(NavHistory(
            id=str(uuid.uuid4()),
            product_id=product_id,
            nav_date=record_date.replace(day=1),
            nav=round(nav_val, 4),
        ))
        if i < len(nav_values) - 1:
            mid_nav = (nav_val + nav_values[i + 1]) / 2 + random.gauss(0, volatility * 0.5)
            records.append(NavHistory(
                id=str(uuid.uuid4()),
                product_id=product_id,
                nav_date=mid_date,
                nav=round(max(mid_nav, 0.5), 4),
            ))

    return records


async def seed_data():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # --- Roles ---
        admin_role = Role(
            id=str(uuid.uuid4()),
            name="admin",
            description="系统管理员，拥有所有权限",
            permissions=[
                "dashboard:view", "products:view", "products:edit",
                "customers:view", "customers:edit", "customers:follow_up",
                "users:manage", "agent:use",
            ],
            menu_keys=["dashboard", "products", "customers", "user-management", "agent"],
        )
        sales_role = Role(
            id=str(uuid.uuid4()),
            name="channel_sales",
            description="渠道销售人员，可查看产品和管理自己的客户",
            permissions=[
                "dashboard:view", "products:view",
                "customers:view", "customers:edit", "customers:follow_up",
                "agent:use",
            ],
            menu_keys=["dashboard", "products", "customers", "agent"],
        )
        session.add(admin_role)
        session.add(sales_role)
        await session.flush()

        # --- Users ---
        admin_user = User(
            id=str(uuid.uuid4()),
            username="admin",
            password_hash=hash_password("admin123"),
            display_name="系统管理员",
            email="admin@shares-admin.com",
            role_id=admin_role.id,
            is_active=True,
        )
        sales_user = User(
            id=str(uuid.uuid4()),
            username="sales_sunyue",
            password_hash=hash_password("sales123"),
            display_name="孙悦",
            email="sunyue@shares-admin.com",
            role_id=sales_role.id,
            is_active=True,
        )
        session.add(admin_user)
        session.add(sales_user)

        # --- Products ---
        products = []
        for p_data in PRODUCTS_DATA:
            product = Product(id=str(uuid.uuid4()), **p_data)
            session.add(product)
            products.append(product)
        await session.flush()

        # --- NAV History ---
        nav_count = 0
        for i, product in enumerate(products):
            nav_records = generate_nav_history(PRODUCTS_DATA[i], product.id)
            for nr in nav_records:
                session.add(nr)
                nav_count += 1

        # --- Customers ---
        customers = []
        month_offsets = [
            17, 15, 14, 13, 11, 10, 8, 6, 4, 2,
            18, 16, 15, 14, 12, 11, 9, 7, 5, 3,
            17, 13, 10, 8, 6, 3, 1, 5, 9, 2,
        ]
        for idx, c_data in enumerate(CUSTOMERS_DATA):
            months_ago = month_offsets[idx] if idx < len(month_offsets) else random.randint(1, 18)
            created = datetime.now() - timedelta(days=months_ago * 30)
            customer = Customer(id=str(uuid.uuid4()), created_at=created, updated_at=created, **c_data)
            session.add(customer)
            customers.append(customer)
        await session.flush()

        # --- Holdings ---
        holdings_map = [
            (0, [0, 1, 4, 11]),
            (1, [0, 3, 12]),
            (2, [1, 2, 5, 14]),
            (3, [0, 3, 7, 12]),
            (4, [1, 4, 16]),
            (5, [0, 2, 4, 8, 13]),
            (6, [1, 2, 4, 5, 16, 14]),
            (7, [0, 7, 22]),
            (8, [1, 2, 16]),
            (9, [3, 4, 7, 10]),
            (10, [0, 7, 12, 15]),
            (11, [1, 14, 16]),
            (12, [0, 3, 12]),
            (13, [7, 10, 22]),
            (14, [1, 2, 4, 16]),
            (15, [0, 12, 13]),
            (16, [1, 2, 5, 14, 16, 11]),
            (17, [0, 4, 10, 22]),
            (18, [1, 5, 14, 19]),
            (19, [2, 4, 10, 16]),
            (20, [0, 3, 7, 12]),
            (21, [4, 10, 13, 22]),
            (22, [0, 3, 7, 12, 15]),
            (23, [1, 2, 14, 16]),
            (24, [0, 5, 12, 13, 20]),
            (25, [1, 4, 10]),
            (26, [0, 7, 11, 22]),
            (27, [2, 4, 5, 14, 19]),
            (28, [1, 10, 16, 19]),
            (29, [0, 3, 7, 12, 22]),
        ]

        for c_idx, p_indices in holdings_map:
            for p_idx in p_indices:
                if p_idx >= len(products):
                    continue
                amount = round(random.uniform(50, 2000), 2)
                shares = round(amount * 10000 / float(products[p_idx].nav), 4)
                days_ago = random.randint(30, 500)
                holding = Holding(
                    id=str(uuid.uuid4()),
                    customer_id=customers[c_idx].id,
                    product_id=products[p_idx].id,
                    shares=shares,
                    amount=amount,
                    purchase_date=date.today() - timedelta(days=days_ago),
                    status="holding",
                )
                session.add(holding)

        # --- Follow-ups ---
        follow_ups_data = [
            (0, 0, "phone", "电话沟通稳健增长一号最新净值表现，客户满意当前收益", date(2026, 3, 28), "下周发送月报"),
            (0, 1, "meeting", "面谈讨论科技先锋混合加仓计划，客户有意追加200万", date(2026, 3, 20), "准备加仓方案"),
            (0, None, "wechat", "微信发送年度投资回顾报告，客户回复很满意", date(2026, 2, 15), None),
            (1, None, "wechat", "微信确认季度账单已收到，询问了货币基金的赎回流程", date(2026, 3, 25), None),
            (1, 0, "phone", "介绍信用债精选产品表现，客户有意增配债券", date(2026, 2, 10), "发送产品说明书"),
            (2, 1, "phone", "介绍科技先锋混合近期表现，客户对AI主题很感兴趣", date(2026, 4, 1), "发送AI行业研报"),
            (2, 5, "email", "发送全球配置QDII产品说明书和最新净值报告", date(2026, 3, 15), "等待客户反馈"),
            (2, None, "meeting", "季度面谈，回顾整体配置方案，客户计划加大投入", date(2026, 1, 20), "制定Q2配置建议"),
            (3, 0, "phone", "向陈丽萍介绍稳健增长一号的分红方案，客户表示满意", date(2026, 3, 30), "下月跟进分红到账"),
            (3, None, "visit", "上门拜访，带去年度礼品和投资报告，客户非常感动", date(2026, 1, 28), None),
            (4, None, "wechat", "刘洋咨询新能源产业股票的认购事宜，有兴趣参与募集", date(2026, 4, 2), "发送认购指南"),
            (4, 1, "phone", "介绍科技先锋近期持仓调整情况，客户表示理解", date(2026, 3, 5), None),
            (5, 2, "meeting", "拜访赵敏讨论资产配置方案，建议增配债券降低组合风险", date(2026, 3, 18), "制作配置建议书"),
            (5, 0, "email", "发送稳健增长一号最新月报和同类产品业绩对比", date(2026, 2, 28), None),
            (5, None, "phone", "季度回访确认客户投资需求变化，赵敏表示满意当前配置", date(2026, 1, 15), None),
            (6, 1, "phone", "黄磊对科技先锋业绩满意，询问是否有类似的新产品", date(2026, 4, 1), "推荐新能源产业股票"),
            (6, None, "meeting", "年度面谈，回顾全年投资表现，客户计划明年增加投资预算", date(2026, 3, 10), "准备年度报告"),
            (6, 5, "phone", "讨论全球配置QDII的美元资产配置比例", date(2026, 2, 5), "提供全球市场分析"),
            (7, 0, "email", "发送稳健增长一号学术分析报告，吴教授对量化策略有研究兴趣", date(2026, 3, 22), "安排与基金经理交流"),
            (7, None, "wechat", "微信分享市场研究文章，吴教授回复有深度见解", date(2026, 2, 18), None),
            (8, 1, "wechat", "周涛关注科技先锋最新持仓变动，对半导体持仓比例有疑问", date(2026, 3, 29), "获取持仓明细回复"),
            (8, 2, "phone", "讨论价值精选股票的投资逻辑和选股标准", date(2026, 2, 22), None),
            (9, 3, "phone", "林婉清确认货币增益宝大额赎回事宜", date(2026, 4, 2), "协助办理赎回"),
            (9, 4, "email", "发送沪深300指数增强产品的量化策略白皮书", date(2026, 3, 8), "等待林婉清反馈"),
            (10, 0, "phone", "孙海平咨询稳健增长一号与短债精选的收益对比", date(2026, 3, 25), "发送收益对比表"),
            (10, 12, "email", "发送短债精选A近半年净值走势和同类排名", date(2026, 3, 10), None),
            (11, 14, "phone", "钱蕊对纳斯达克100 QDII美股配置比例表示满意", date(2026, 4, 1), "推荐半导体主题"),
            (11, 1, "wechat", "微信讨论科技先锋混合近期AI持仓调整", date(2026, 3, 18), None),
            (12, 0, "phone", "冯国庆咨询稳健增长一号的分红频率和到账时间", date(2026, 3, 28), "下次分红时提醒"),
            (12, 3, "visit", "上门探访退休客户冯国庆，送去季度报告和节日问候", date(2026, 2, 5), None),
            (13, 10, "email", "发送中证500指数增强产品说明书给徐婷婷", date(2026, 3, 20), "跟进购买意向"),
            (14, 16, "phone", "杨帆对半导体主题股票近期涨幅非常满意，考虑加仓", date(2026, 4, 2), "准备加仓方案"),
            (14, 1, "wechat", "分享科技先锋混合季度报告，杨帆认可投资逻辑", date(2026, 3, 12), None),
            (15, 0, "phone", "郑晓燕咨询稳健增长一号与信用债精选的风险收益比", date(2026, 3, 22), "制作对比分析"),
            (16, 14, "meeting", "马云飞面谈讨论纳斯达克QDII大额申购，计划配置500万", date(2026, 3, 30), "准备大额申购材料"),
            (16, 1, "phone", "讨论科技先锋混合持仓行业分布，客户认可AI布局", date(2026, 3, 15), None),
            (16, 5, "email", "发送全球配置QDII最新月报和汇率影响分析", date(2026, 2, 20), None),
            (17, 22, "email", "发送可转债增强产品白皮书给许文博教授", date(2026, 3, 18), "安排学术交流"),
            (18, 14, "phone", "朱丽丽咨询纳斯达克100 QDII近期波动原因", date(2026, 4, 1), "发送市场分析报告"),
            (18, 5, "wechat", "讨论全球配置QDII持仓调整计划", date(2026, 3, 5), None),
            (19, 2, "phone", "高志刚分析价值精选股票选股逻辑，提出专业见解", date(2026, 3, 28), "约基金经理交流"),
            (19, 4, "email", "发送沪深300指数增强超额收益归因分析", date(2026, 3, 10), None),
            (20, 0, "phone", "吕秀英确认稳健增长一号季度分红已到账", date(2026, 3, 15), None),
            (21, 10, "phone", "谢文杰咨询中证500指数增强与沪深300的差异", date(2026, 3, 25), "发送指数对比报告"),
            (22, 7, "meeting", "韩冰面谈讨论大额债券配置方案，偏好低风险策略", date(2026, 3, 20), "定制债券配置方案"),
            (22, 12, "phone", "介绍短债精选A的久期管理策略", date(2026, 2, 28), None),
            (23, 16, "phone", "田甜对半导体主题股票非常看好，计划分批建仓", date(2026, 4, 2), "制定定投方案"),
            (23, 1, "wechat", "分享科技先锋混合年度投资回顾", date(2026, 2, 15), None),
            (24, 12, "meeting", "方明远面谈讨论红利优选股票的长期配置价值", date(2026, 3, 28), "准备分红历史数据"),
            (24, 0, "email", "发送稳健增长一号与定期开放债券的收益对比", date(2026, 3, 8), None),
            (25, 1, "wechat", "曹睿关注科技先锋混合每周净值更新", date(2026, 3, 30), None),
            (26, 0, "phone", "邓丽君确认稳健增长一号季度分红方案", date(2026, 3, 22), "分红到账后通知"),
            (27, 14, "phone", "潘伟对纳斯达克QDII大幅上涨表示满意，考虑加仓至1000万", date(2026, 4, 1), "准备超大额方案"),
            (27, 2, "meeting", "面谈讨论价值精选股票长期投资策略", date(2026, 3, 15), "提供估值分析"),
            (27, 5, "email", "发送全球配置QDII季度持仓明细", date(2026, 2, 25), None),
            (28, 1, "phone", "叶倩从专业角度分析科技先锋持仓结构，给出正面评价", date(2026, 3, 28), None),
            (28, 10, "email", "发送中证500指数增强因子暴露分析报告", date(2026, 3, 5), "等待专业反馈"),
            (29, 7, "phone", "沈佳琪以业内视角评估信用债精选的信用分析框架", date(2026, 3, 25), "约信评团队交流"),
            (29, 12, "wechat", "讨论短债精选A的久期策略和信用资质", date(2026, 3, 10), None),
        ]

        for c_idx, p_idx, contact, content, f_date, action in follow_ups_data:
            follow_up = FollowUp(
                id=str(uuid.uuid4()),
                customer_id=customers[c_idx].id,
                product_id=products[p_idx].id if p_idx is not None else None,
                contact_type=contact,
                content=content,
                follow_up_date=f_date,
                next_action=action,
            )
            session.add(follow_up)

        await session.commit()
        print(f"Seeded:")
        print(f"  - 2 roles (admin, channel_sales)")
        print(f"  - 2 users (admin/admin123, sales_sunyue/sales123)")
        print(f"  - {len(products)} products")
        print(f"  - {nav_count} NAV history records")
        print(f"  - {len(customers)} customers")
        print(f"  - {sum(len(p) for _, p in holdings_map)} holdings")
        print(f"  - {len(follow_ups_data)} follow-ups")


if __name__ == "__main__":
    asyncio.run(seed_data())
