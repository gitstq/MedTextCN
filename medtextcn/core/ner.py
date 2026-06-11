# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

中文医疗NER引擎模块

基于规则+词典的混合NER引擎，支持疾病、症状、药物、检查项目、
解剖部位、治疗方案等实体类型的识别。不依赖深度学习模型，开箱即用。
"""

from __future__ import annotations

import logging
import re
from typing import Dict, List, Optional, Set, Tuple

from medtextcn.config import MedTextCNConfig
from medtextcn.utils.constants import ENTITY_TYPE_LABELS, EntityType

logger = logging.getLogger(__name__)


class MedicalEntity:
    """医学实体数据类

    Attributes:
        text: 实体原文文本
        type: 实体类型
        start: 实体在原文中的起始位置（字符偏移）
        end: 实体在原文中的结束位置（字符偏移，不含）
        confidence: 识别置信度 (0.0-1.0)
        normalized: 标准化名称（可选）
    """

    __slots__ = ("text", "type", "start", "end", "confidence", "normalized")

    def __init__(
        self,
        text: str,
        entity_type: str,
        start: int,
        end: int,
        confidence: float = 1.0,
        normalized: Optional[str] = None,
    ) -> None:
        self.text = text
        self.type = entity_type
        self.start = start
        self.end = end
        self.confidence = confidence
        self.normalized = normalized or text

    def to_dict(self) -> Dict[str, object]:
        """转换为字典格式"""
        return {
            "text": self.text,
            "type": self.type,
            "start": self.start,
            "end": self.end,
            "confidence": self.confidence,
            "normalized": self.normalized,
        }

    def __repr__(self) -> str:
        return (
            f"MedicalEntity(text={self.text!r}, type={self.type}, "
            f"start={self.start}, end={self.end}, "
            f"confidence={self.confidence:.2f})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MedicalEntity):
            return NotImplemented
        return (
            self.text == other.text
            and self.type == other.type
            and self.start == other.start
            and self.end == other.end
        )

    def __hash__(self) -> int:
        return hash((self.text, self.type, self.start, self.end))


class ChineseMedicalNER:
    """中文医疗NER引擎

    基于规则+词典的混合NER引擎，支持以下实体类型：
    - DISEASE: 疾病
    - SYMPTOM: 症状
    - DRUG: 药物
    - TEST: 检查项目
    - ANATOMY: 解剖部位
    - TREATMENT: 治疗方案

    使用内置医学实体词典进行精确匹配和模糊匹配。

    Args:
        config: MedTextCNConfig配置实例，可选

    Examples:
        >>> ner = ChineseMedicalNER()
        >>> entities = ner.extract("患者因糖尿病入院，伴有头晕、恶心症状")
        >>> for e in entities:
        ...     print(f"{e.text} -> {e.type}")
        糖尿病 -> DISEASE
        头晕 -> SYMPTOM
        恶心 -> SYMPTOM
    """

    def __init__(self, config: Optional[MedTextCNConfig] = None) -> None:
        self._config = config or MedTextCNConfig()
        self._dictionaries: Dict[str, Set[str]] = {}
        self._compiled_patterns: Dict[str, List[re.Pattern]] = {}
        self._init_dictionaries()
        self._compile_patterns()
        logger.info("ChineseMedicalNER 初始化完成")

    def _init_dictionaries(self) -> None:
        """初始化内置医学实体词典

        每个实体类型包含50+条目，涵盖常见中文医学术语。
        """
        # ============================================================
        # 疾病词典 (DISEASE)
        # ============================================================
        self._dictionaries[EntityType.DISEASE] = {
            # 内分泌代谢疾病
            "糖尿病", "1型糖尿病", "2型糖尿病", "妊娠期糖尿病",
            "甲状腺功能亢进", "甲亢", "甲状腺功能减退", "甲减",
            "甲状腺结节", "高脂血症", "痛风", "骨质疏松",
            "代谢综合征", "肾上腺皮质功能减退",
            # 心血管疾病
            "高血压", "冠心病", "冠状动脉粥样硬化性心脏病",
            "心肌梗死", "心绞痛", "心律失常", "房颤",
            "心力衰竭", "心衰", "心肌炎", "心包炎",
            "先天性心脏病", "风湿性心脏病", "肺心病",
            "动脉粥样硬化", "主动脉夹层", "深静脉血栓",
            # 呼吸系统疾病
            "肺炎", "支气管肺炎", "大叶性肺炎",
            "慢性阻塞性肺疾病", "慢阻肺", "COPD",
            "支气管哮喘", "哮喘", "慢性支气管炎",
            "肺气肿", "肺结核", "肺癌", "肺纤维化",
            "胸腔积液", "气胸", "肺栓塞", "呼吸衰竭",
            # 消化系统疾病
            "胃炎", "慢性胃炎", "萎缩性胃炎", "浅表性胃炎",
            "胃溃疡", "十二指肠溃疡", "消化性溃疡",
            "胃食管反流病", "反流性食管炎",
            "肝硬化", "脂肪肝", "酒精性肝病",
            "胆囊炎", "胆结石", "胆囊结石",
            "急性胰腺炎", "慢性胰腺炎",
            "肠梗阻", "阑尾炎", "溃疡性结肠炎",
            "克罗恩病", "结直肠癌", "胃癌", "肝癌",
            "消化道出血", "上消化道出血",
            # 泌尿系统疾病
            "肾炎", "慢性肾炎", "IgA肾病",
            "肾病综合征", "肾功能不全", "肾衰竭", "尿毒症",
            "肾结石", "输尿管结石", "膀胱结石",
            "尿路感染", "泌尿系感染", "前列腺增生",
            "前列腺炎", "膀胱癌", "肾癌",
            # 神经系统疾病
            "脑梗死", "脑梗塞", "脑出血", "蛛网膜下腔出血",
            "脑卒中", "中风", "癫痫", "帕金森病",
            "阿尔茨海默病", "老年性痴呆",
            "脑膜炎", "脑炎", "偏头痛", "三叉神经痛",
            "面神经麻痹", "吉兰-巴雷综合征",
            "多发性硬化", "重症肌无力",
            # 血液系统疾病
            "贫血", "缺铁性贫血", "再生障碍性贫血",
            "溶血性贫血", "地中海贫血", "白血病",
            "淋巴瘤", "血小板减少性紫癜",
            "血友病", "骨髓增生异常综合征",
            # 风湿免疫疾病
            "类风湿关节炎", "系统性红斑狼疮", "狼疮",
            "强直性脊柱炎", "干燥综合征",
            "皮肌炎", "硬皮病", "血管炎",
            "骨关节炎", "痛风性关节炎",
            # 感染性疾病
            "上呼吸道感染", "感冒", "流感",
            "新型冠状病毒感染", "新冠肺炎", "COVID-19",
            "结核病", "病毒性肝炎", "乙型肝炎", "乙肝",
            "丙型肝炎", "丙肝", "艾滋病", "HIV感染",
            "梅毒", "伤寒", "败血症", "感染性休克",
            # 妇科疾病
            "子宫肌瘤", "卵巢囊肿", "多囊卵巢综合征",
            "子宫内膜异位症", "宫颈癌", "子宫内膜癌",
            # 其他
            "过敏性疾病", "过敏性休克", "甲状腺癌",
            "乳腺癌", "营养不良", "肥胖症",
        }

        # ============================================================
        # 症状词典 (SYMPTOM)
        # ============================================================
        self._dictionaries[EntityType.SYMPTOM] = {
            # 全身症状
            "发热", "高热", "低热", "反复发热", "间歇性发热",
            "畏寒", "寒战", "乏力", "疲劳", "消瘦",
            "体重下降", "体重增加", "水肿", "浮肿",
            "盗汗", "多汗", "无汗", "脱水",
            # 疼痛相关
            "头痛", "偏头痛", "头晕", "眩晕",
            "胸痛", "胸闷", "心悸", "气短",
            "腹痛", "腹胀", "腰痛", "背痛",
            "关节痛", "肌肉痛", "骨痛",
            "咽喉痛", "牙痛", "耳痛",
            "痛经", "乳房胀痛",
            # 呼吸系统症状
            "咳嗽", "干咳", "咳痰", "咯血",
            "呼吸困难", "喘息", "气促",
            "鼻塞", "流涕", "打喷嚏",
            "咽痛", "声音嘶哑",
            # 消化系统症状
            "恶心", "呕吐", "腹泻", "便秘",
            "便血", "黑便", "呕血",
            "食欲不振", "厌食", "反酸", "烧心",
            "吞咽困难", "吞咽疼痛",
            "肛门坠胀", "里急后重",
            # 神经系统症状
            "意识障碍", "昏迷", "嗜睡",
            "抽搐", "震颤", "麻木",
            "感觉异常", "肢体无力", "偏瘫",
            "失语", "视力模糊", "复视",
            "听力下降", "耳鸣",
            # 泌尿系统症状
            "尿频", "尿急", "尿痛", "血尿",
            "少尿", "无尿", "多尿", "夜尿增多",
            "排尿困难", "尿失禁",
            # 皮肤症状
            "皮疹", "瘙痒", "荨麻疹",
            "皮肤黄染", "黄疸", "苍白",
            "出血点", "紫癜", "瘀斑",
            "皮肤干燥", "脱屑",
            # 精神症状
            "失眠", "焦虑", "抑郁", "烦躁",
            "易怒", "记忆力减退", "注意力不集中",
            # 其他
            "口干", "口渴", "多饮", "多食",
            "月经紊乱", "闭经", "阴道出血",
            "乳房肿块", "颈部肿块",
        }

        # ============================================================
        # 药物词典 (DRUG)
        # ============================================================
        self._dictionaries[EntityType.DRUG] = {
            # 解热镇痛药
            "阿司匹林", "布洛芬", "对乙酰氨基酚", "扑热息痛",
            "双氯芬酸", "吲哚美辛", "塞来昔布", "美洛昔康",
            "尼美舒利", "洛索洛芬",
            # 抗感染药物
            "阿莫西林", "头孢氨苄", "头孢克洛", "头孢曲松",
            "头孢呋辛", "头孢地尼", "阿奇霉素", "克拉霉素",
            "左氧氟沙星", "莫西沙星", "环丙沙星",
            "甲硝唑", "奥硝唑", "替硝唑",
            "青霉素", "红霉素", "庆大霉素",
            "万古霉素", "亚胺培南", "美罗培南",
            "氟康唑", "伊曲康唑", "伏立康唑",
            "阿昔洛韦", "更昔洛韦", "利巴韦林",
            "奥司他韦", "帕拉米韦",
            "异烟肼", "利福平", "乙胺丁醇", "吡嗪酰胺",
            # 心血管药物
            "硝苯地平", "氨氯地平", "非洛地平",
            "缬沙坦", "氯沙坦", "厄贝沙坦",
            "依那普利", "贝那普利", "培哚普利",
            "美托洛尔", "比索洛尔", "阿替洛尔",
            "氢氯噻嗪", "呋塞米", "螺内酯",
            "阿托伐他汀", "瑞舒伐他汀", "辛伐他汀",
            "氯吡格雷", "华法林", "利伐沙班",
            "硝酸甘油", "硝酸异山梨酯",
            "地高辛", "胺碘酮", "普罗帕酮",
            # 降糖药物
            "二甲双胍", "格列美脲", "格列齐特",
            "阿卡波糖", "吡格列酮",
            "西格列汀", "利拉鲁肽", "艾塞那肽",
            "甘精胰岛素", "门冬胰岛素", "预混胰岛素",
            "恩格列净", "达格列净",
            # 消化系统药物
            "奥美拉唑", "泮托拉唑", "雷贝拉唑",
            "兰索拉唑", "埃索美拉唑",
            "多潘立酮", "莫沙必利", "伊托必利",
            "蒙脱石散", "双歧杆菌", "枯草杆菌",
            "铝碳酸镁", "硫糖铝", "铋剂",
            "熊去氧胆酸", "复方甘草酸苷",
            # 呼吸系统药物
            "沙丁胺醇", "布地奈德", "沙美特罗",
            "噻托溴铵", "异丙托溴铵",
            "氨溴索", "溴己新", "乙酰半胱氨酸",
            "孟鲁司特", "扎鲁司特",
            "右美沙芬", "喷托维林",
            # 神经系统药物
            "卡马西平", "丙戊酸钠", "苯妥英钠",
            "左乙拉西坦", "拉莫三嗪",
            "加巴喷丁", "普瑞巴林",
            "多巴丝肼", "恩他卡朋", "普拉克索",
            "苯海索", "金刚烷胺",
            "阿米替林", "度洛西汀", "文拉法辛",
            "舍曲林", "氟西汀", "帕罗西汀",
            "艾司唑仑", "唑吡坦", "地西泮",
            "氯硝西泮", "劳拉西泮",
            # 抗肿瘤药物
            "顺铂", "卡铂", "奥沙利铂",
            "紫杉醇", "多西他赛",
            "环磷酰胺", "多柔比星", "表柔比星",
            "甲氨蝶呤", "氟尿嘧啶", "吉西他滨",
            "伊马替尼", "索拉非尼", "舒尼替尼",
            "利妥昔单抗", "曲妥珠单抗", "贝伐珠单抗",
            "PD-1抑制剂", "PD-L1抑制剂",
            # 中成药
            "连花清瘟", "双黄连", "板蓝根",
            "藿香正气", "六味地黄丸", "逍遥丸",
            "复方丹参滴丸", "速效救心丸", "麝香保心丸",
            "安宫牛黄丸", "云南白药", "三七粉",
            # 其他
            "地塞米松", "泼尼松", "甲泼尼龙",
            "氯化钾", "葡萄糖酸钙", "碳酸钙",
            "维生素D", "碳酸氢钠", "氯化钠",
            "葡萄糖", "氨基酸", "脂肪乳",
        }

        # ============================================================
        # 检查项目词典 (TEST)
        # ============================================================
        self._dictionaries[EntityType.TEST] = {
            # 实验室检查
            "血常规", "血细胞分析", "白细胞计数", "红细胞计数",
            "血红蛋白", "血小板计数", "网织红细胞",
            "尿常规", "尿蛋白", "尿糖", "尿酮体",
            "尿沉渣", "尿微量白蛋白",
            "大便常规", "大便隐血", "粪便检查",
            "肝功能", "肾功能", "血糖",
            "糖化血红蛋白", "空腹血糖", "餐后血糖",
            "血脂", "血脂四项", "血脂六项",
            "电解质", "血气分析", "凝血功能",
            "D-二聚体", "纤维蛋白原",
            "C反应蛋白", "CRP", "降钙素原", "PCT",
            "血沉", "ESR",
            "甲状腺功能", "甲功三项", "甲功五项",
            "肿瘤标志物", "AFP", "CEA", "CA125", "CA199",
            "PSA", "NSE", "CYFRA21-1",
            "糖类抗原", "铁蛋白",
            "乙肝五项", "丙肝抗体", "HIV抗体",
            "梅毒抗体", "结核菌素试验", "T-SPOT",
            "血培养", "痰培养", "尿培养", "药敏试验",
            "免疫球蛋白", "补体", "抗核抗体", "ANA",
            "类风湿因子", "RF", "抗CCP抗体",
            "HLA-B27", "抗双链DNA",
            # 影像学检查
            "X线", "X线检查", "胸片", "腹部平片",
            "CT", "CT扫描", "增强CT", "螺旋CT",
            "头部CT", "胸部CT", "腹部CT", "盆腔CT",
            "MRI", "磁共振", "磁共振成像",
            "头部MRI", "脊柱MRI", "关节MRI",
            "B超", "B型超声", "彩色多普勒超声",
            "腹部超声", "心脏超声", "超声心动图",
            "乳腺超声", "甲状腺超声", "血管超声",
            "PET-CT", "PET", "骨扫描", "SPECT",
            "DSA", "数字减影血管造影",
            "钼靶", "乳腺钼靶",
            # 功能检查
            "心电图", "ECG", "动态心电图", "Holter",
            "脑电图", "EEG", "肌电图", "EMG",
            "肺功能检查", "肺功能", "通气功能",
            "支气管镜", "胃镜", "肠镜",
            "结肠镜", "十二指肠镜", "胶囊内镜",
            "腹腔镜", "胸腔镜", "关节镜",
            "宫腔镜", "阴道镜",
            "穿刺活检", "骨髓穿刺", "淋巴结活检",
            "病理检查", "冰冻切片",
            "眼底检查", "听力检查", "脑干听觉诱发电位",
            "运动平板试验", "冠脉造影",
        }

        # ============================================================
        # 解剖部位词典 (ANATOMY)
        # ============================================================
        self._dictionaries[EntityType.ANATOMY] = {
            # 头部
            "头部", "头皮", "颅骨", "大脑", "小脑", "脑干",
            "额叶", "颞叶", "顶叶", "枕叶",
            "垂体", "下丘脑",
            "眼睛", "眼球", "角膜", "晶状体", "视网膜",
            "耳", "外耳", "中耳", "内耳", "鼓膜",
            "鼻", "鼻腔", "鼻窦", "鼻咽",
            "口腔", "舌", "牙齿", "牙龈", "扁桃体",
            "咽喉", "声带", "甲状腺", "甲状旁腺",
            "腮腺", "颌下腺",
            # 颈部
            "颈部", "颈椎", "颈动脉", "颈静脉", "气管", "食管",
            # 胸部
            "胸部", "胸骨", "肋骨", "胸膜",
            "肺", "左肺", "右肺", "肺叶", "支气管",
            "纵隔", "胸腺",
            "心脏", "心房", "心室", "心包", "瓣膜",
            "冠状动脉", "主动脉", "二尖瓣", "三尖瓣",
            "乳房", "乳腺",
            # 腹部
            "腹部", "腹膜",
            "肝脏", "左肝", "右肝", "肝叶",
            "胆囊", "胆管", "胆总管",
            "脾脏", "脾",
            "胰腺", "胰头", "胰体", "胰尾",
            "胃", "胃底", "胃体", "胃窦", "幽门",
            "十二指肠", "空肠", "回肠",
            "结肠", "盲肠", "升结肠", "横结肠", "降结肠", "乙状结肠",
            "直肠", "阑尾",
            "肛门", "肛管",
            "肾脏", "左肾", "右肾", "肾盂", "输尿管",
            "膀胱", "尿道",
            "前列腺", "精囊腺",
            "子宫", "宫颈", "子宫内膜", "输卵管", "卵巢",
            "阴道", "外阴",
            # 脊柱和四肢
            "脊柱", "颈椎", "胸椎", "腰椎", "骶椎", "尾椎",
            "椎间盘", "脊髓", "马尾神经",
            "肩关节", "肘关节", "腕关节",
            "髋关节", "膝关节", "踝关节",
            "上肢", "下肢", "手臂", "前臂", "手腕", "手指",
            "大腿", "小腿", "足", "脚踝",
            "股骨", "胫骨", "腓骨", "肱骨", "桡骨", "尺骨",
            "锁骨", "肩胛骨", "骨盆", "髌骨",
            "肌肉", "韧带", "肌腱", "筋膜",
            "皮肤", "皮下组织",
            "血管", "动脉", "静脉", "毛细血管",
            "淋巴结", "淋巴管",
            "神经系统", "中枢神经", "周围神经",
        }

        # ============================================================
        # 治疗方案词典 (TREATMENT)
        # ============================================================
        self._dictionaries[EntityType.TREATMENT] = {
            # 手术治疗
            "手术", "切除术", "根治术", "姑息手术",
            "微创手术", "腹腔镜手术", "胸腔镜手术",
            "开颅手术", "开胸手术", "开腹手术",
            "活检", "穿刺", "介入治疗", "消融术",
            "支架植入", "起搏器植入", "瓣膜置换",
            "关节置换", "髋关节置换", "膝关节置换",
            "阑尾切除术", "胆囊切除术", "脾切除术",
            "胃切除术", "肠切除术", "肝切除术",
            "肺叶切除术", "肾切除术", "子宫切除术",
            "甲状腺切除术", "乳腺切除术",
            "骨折内固定", "骨折复位",
            "缝合", "清创", "引流",
            # 药物治疗
            "药物治疗", "化疗", "化学治疗",
            "放疗", "放射治疗", "靶向治疗",
            "免疫治疗", "内分泌治疗", "激素治疗",
            "抗感染治疗", "抗生素治疗",
            "降压治疗", "降糖治疗", "降脂治疗",
            "抗凝治疗", "溶栓治疗",
            "止痛治疗", "营养支持",
            "中药治疗", "中医治疗",
            # 其他治疗
            "输血", "输液", "吸氧",
            "透析", "血液透析", "腹膜透析",
            "呼吸机", "无创通气", "有创通气",
            "ECMO", "体外膜肺氧合",
            "心脏复苏", "心肺复苏", "CPR",
            "物理治疗", "康复治疗", "理疗",
            "针灸", "推拿", "按摩",
            "冷冻治疗", "热疗", "光疗",
            "心理治疗", "精神治疗",
            "监护", "隔离", "隔离观察",
        }

        logger.info(
            f"医学词典加载完成: "
            + ", ".join(
                f"{etype}({len(entries)})"
                for etype, entries in self._dictionaries.items()
            )
        )

    def _compile_patterns(self) -> None:
        """编译正则表达式模式用于实体识别

        为每个实体类型构建正则模式，用于辅助词典匹配。
        """
        # 疾病相关模式
        self._compiled_patterns[EntityType.DISEASE] = [
            re.compile(r'[\u4e00-\u9fa5]{2,8}(?:炎|病|症|癌|瘤|结石|囊肿)'),
            re.compile(r'(?:慢性|急性|亚急性|原发性|继发性|先天性|后天性)'
                       r'[\u4e00-\u9fa5]{2,6}(?:炎|病|症)'),
            re.compile(r'(?:高|低)[\u4e00-\u9fa5]{1,4}(?:血症|血症)'),
        ]

        # 症状相关模式
        self._compiled_patterns[EntityType.SYMPTOM] = [
            re.compile(r'[\u4e00-\u9fa5]{1,4}(?:痛|痛|胀|闷|慌|悸|麻|痒|咳)'),
            re.compile(r'[\u4e00-\u9fa5]{1,4}(?:发热|水肿|出血|呕吐|腹泻|便秘)'),
            re.compile(r'(?:反复|阵发性|持续性|间歇性|进行性)'
                       r'[\u4e00-\u9fa5]{1,6}'),
        ]

        # 药物相关模式
        self._compiled_patterns[EntityType.DRUG] = [
            re.compile(r'[\u4e00-\u9fa5]{2,6}(?:片|胶囊|颗粒|注射液|口服液|散|丸|膏|贴|栓|滴眼液)'),
            re.compile(r'[A-Za-z]+(?:林|西林|沙星|他汀|普利|洛尔|唑仑|匹林|霉素|昔布|地平|列净|格列)'),
        ]

        # 检查项目相关模式
        self._compiled_patterns[EntityType.TEST] = [
            re.compile(r'[\u4e00-\u9fa5]{2,6}(?:检查|检测|化验|扫描|造影|超声|镜检查|功能检查)'),
            re.compile(r'(?:血|尿|大便|肝|肾|心)[\u4e00-\u9fa5]{0,4}(?:功能|常规|分析)'),
        ]

        # 解剖部位相关模式
        self._compiled_patterns[EntityType.ANATOMY] = [
            re.compile(r'[\u4e00-\u9fa5]{1,3}(?:骨|肌|膜|神经|动脉|静脉|管|窦|房|室|叶)'),
            re.compile(r'(?:左|右|双侧|上|下|前|后|中)[\u4e00-\u9fa5]{1,4}'),
        ]

        # 治疗方案相关模式
        self._compiled_patterns[EntityType.TREATMENT] = [
            re.compile(r'[\u4e00-\u9fa5]{2,6}(?:术|治疗|疗法|切除|置换|植入|引流)'),
            re.compile(r'(?:药物|手术|化疗|放疗|免疫|靶向|介入)[\u4e00-\u9fa5]{0,4}(?:治疗|疗法)'),
        ]

    def extract(
        self,
        text: str,
        entity_types: Optional[List[str]] = None,
        confidence_threshold: Optional[float] = None,
    ) -> List[MedicalEntity]:
        """从文本中提取医学实体

        使用词典精确匹配和正则模式匹配进行实体识别。

        Args:
            text: 待分析的中文医疗文本
            entity_types: 指定要提取的实体类型列表，None表示提取所有类型
            confidence_threshold: 置信度阈值，低于此值的实体将被过滤

        Returns:
            MedicalEntity列表，按出现位置排序

        Raises:
            ValueError: 当输入文本为空时
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")

        threshold = confidence_threshold or self._config.ner_confidence_threshold
        target_types = entity_types or list(EntityType)

        all_entities: List[MedicalEntity] = []

        # 第一轮：词典精确匹配（高置信度）
        for etype in target_types:
            if etype not in self._dictionaries:
                continue
            entities = self._match_dictionary(text, etype, confidence=0.95)
            all_entities.extend(entities)

        # 第二轮：正则模式匹配（中等置信度）
        for etype in target_types:
            if etype not in self._compiled_patterns:
                continue
            entities = self._match_patterns(text, etype, confidence=0.7)
            all_entities.extend(entities)

        # 第三轮：模糊匹配（低置信度，仅在启用时）
        if self._config.enable_fuzzy_matching:
            for etype in target_types:
                if etype not in self._dictionaries:
                    continue
                entities = self._match_fuzzy(text, etype, confidence=0.5)
                all_entities.extend(entities)

        # 去重和过滤
        unique_entities = self._deduplicate(all_entities)
        filtered = [
            e for e in unique_entities
            if e.confidence >= threshold
        ]

        # 按起始位置排序
        filtered.sort(key=lambda e: (e.start, -len(e.text)))

        logger.debug(f"从文本中提取到 {len(filtered)} 个医学实体")
        return filtered

    def _match_dictionary(
        self, text: str, entity_type: str, confidence: float
    ) -> List[MedicalEntity]:
        """词典精确匹配

        在文本中查找词典中的所有词条，记录位置。

        Args:
            text: 输入文本
            entity_type: 实体类型
            confidence: 匹配置信度

        Returns:
            匹配到的实体列表
        """
        entities: List[MedicalEntity] = []
        dictionary = self._dictionaries.get(entity_type, set())

        for term in dictionary:
            start = 0
            while True:
                pos = text.find(term, start)
                if pos == -1:
                    break
                entities.append(
                    MedicalEntity(
                        text=term,
                        entity_type=entity_type,
                        start=pos,
                        end=pos + len(term),
                        confidence=confidence,
                    )
                )
                start = pos + len(term)

        return entities

    def _match_patterns(
        self, text: str, entity_type: str, confidence: float
    ) -> List[MedicalEntity]:
        """正则模式匹配

        使用预编译的正则表达式模式匹配实体。

        Args:
            text: 输入文本
            entity_type: 实体类型
            confidence: 匹配置信度

        Returns:
            匹配到的实体列表
        """
        entities: List[MedicalEntity] = []
        patterns = self._compiled_patterns.get(entity_type, [])

        for pattern in patterns:
            for match in pattern.finditer(text):
                matched_text = match.group()
                # 过滤过短或过长的匹配
                if len(matched_text) < 2 or len(matched_text) > 15:
                    continue
                # 过滤纯标点或数字
                if not any('\u4e00' <= c <= '\u9fa5' for c in matched_text):
                    continue
                entities.append(
                    MedicalEntity(
                        text=matched_text,
                        entity_type=entity_type,
                        start=match.start(),
                        end=match.end(),
                        confidence=confidence,
                    )
                )

        return entities

    def _match_fuzzy(
        self, text: str, entity_type: str, confidence: float
    ) -> List[MedicalEntity]:
        """模糊匹配

        使用子串匹配策略，在词典词条的部分匹配中寻找潜在实体。

        Args:
            text: 输入文本
            entity_type: 实体类型
            confidence: 匹配置信度

        Returns:
            匹配到的实体列表
        """
        entities: List[MedicalEntity] = []
        dictionary = self._dictionaries.get(entity_type, set())

        for term in dictionary:
            # 对于较长的词条（>=4字），尝试子串匹配
            if len(term) < 4:
                continue
            # 取词条的核心部分（去掉修饰词）
            core = term
            for prefix in ("慢性", "急性", "亚急性", "原发性", "继发性", "先天性"):
                if core.startswith(prefix):
                    core = core[len(prefix):]
                    break
            if len(core) < 2:
                continue

            start = 0
            while True:
                pos = text.find(core, start)
                if pos == -1:
                    break
                # 检查是否已被精确匹配覆盖
                entities.append(
                    MedicalEntity(
                        text=core,
                        entity_type=entity_type,
                        start=pos,
                        end=pos + len(core),
                        confidence=confidence,
                    )
                )
                start = pos + len(core)

        return entities

    def _deduplicate(
        self, entities: List[MedicalEntity]
    ) -> List[MedicalEntity]:
        """实体去重

        当多个实体重叠时，保留置信度最高且最长的实体。

        Args:
            entities: 待去重的实体列表

        Returns:
            去重后的实体列表
        """
        if not entities:
            return []

        # 按置信度降序、长度降序排序
        sorted_entities = sorted(
            entities,
            key=lambda e: (e.confidence, len(e.text)),
            reverse=True,
        )

        result: List[MedicalEntity] = []
        occupied: List[Tuple[int, int]] = []

        for entity in sorted_entities:
            # 检查是否与已有实体重叠
            overlap = False
            for occ_start, occ_end in occupied:
                if entity.start < occ_end and entity.end > occ_start:
                    overlap = True
                    break

            if not overlap:
                result.append(entity)
                occupied.append((entity.start, entity.end))

        return result

    def get_supported_entity_types(self) -> List[str]:
        """获取支持的实体类型列表

        Returns:
            实体类型字符串列表
        """
        return list(EntityType)

    def get_dictionary_stats(self) -> Dict[str, int]:
        """获取各实体类型词典的词条数量

        Returns:
            {实体类型: 词条数量} 字典
        """
        return {
            etype: len(entries)
            for etype, entries in self._dictionaries.items()
        }

    def add_custom_entities(
        self, entity_type: str, terms: List[str]
    ) -> None:
        """添加自定义实体词条

        Args:
            entity_type: 实体类型
            terms: 要添加的词条列表

        Raises:
            ValueError: 当实体类型不在支持范围内时
        """
        if entity_type not in EntityType:
            raise ValueError(
                f"不支持的实体类型: {entity_type}，"
                f"支持的类型: {list(EntityType)}"
            )
        if entity_type not in self._dictionaries:
            self._dictionaries[entity_type] = set()
        self._dictionaries[entity_type].update(terms)
        logger.info(
            f"为 {entity_type} 添加了 {len(terms)} 个自定义词条"
        )
