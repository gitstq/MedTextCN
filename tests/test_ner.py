# -*- coding: utf-8 -*-
"""
MedTextCN NER（命名实体识别）模块测试
"""

import pytest


class TestNERDisease:
    """疾病实体识别测试"""

    def test_detect_diabetes(self):
        """测试识别糖尿病"""
        from medtextcn.__main__ import _simple_ner

        text = "患者因糖尿病入院治疗"
        result = _simple_ner(text)
        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        assert len(disease_entities) > 0
        assert any("糖尿病" in e["text"] for e in disease_entities)

    def test_detect_type2_diabetes(self):
        """测试识别2型糖尿病"""
        from medtextcn.__main__ import _simple_ner

        text = "诊断为2型糖尿病，需长期服药"
        result = _simple_ner(text)
        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        assert len(disease_entities) > 0
        assert any("2型糖尿病" in e["text"] for e in disease_entities)

    def test_detect_hypertension(self):
        """测试识别高血压"""
        from medtextcn.__main__ import _simple_ner

        text = "合并高血压3级，极高危"
        result = _simple_ner(text)
        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        assert len(disease_entities) > 0
        assert any("高血压" in e["text"] for e in disease_entities)

    def test_detect_multiple_diseases(self):
        """测试识别多种疾病"""
        from medtextcn.__main__ import _simple_ner

        text = "患者有冠心病、高血压、糖尿病病史"
        result = _simple_ner(text)
        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        assert len(disease_entities) >= 3

    def test_no_disease_in_normal_text(self):
        """测试普通文本不产生疾病实体"""
        from medtextcn.__main__ import _simple_ner

        text = "今天天气很好，适合出门散步"
        result = _simple_ner(text)
        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        assert len(disease_entities) == 0


class TestNERSymptom:
    """症状实体识别测试"""

    def test_detect_headache(self):
        """测试识别头痛"""
        from medtextcn.__main__ import _simple_ner

        text = "患者主诉头痛三天"
        result = _simple_ner(text)
        symptom_entities = [e for e in result["entities"] if e["type"] == "SYMPTOM"]
        assert len(symptom_entities) > 0
        assert any("头痛" in e["text"] for e in symptom_entities)

    def test_detect_fever(self):
        """测试识别发热"""
        from medtextcn.__main__ import _simple_ner

        text = "体温38.5度，持续发热"
        result = _simple_ner(text)
        symptom_entities = [e for e in result["entities"] if e["type"] == "SYMPTOM"]
        assert len(symptom_entities) > 0
        assert any("发热" in e["text"] for e in symptom_entities)

    def test_detect_cough(self):
        """测试识别咳嗽"""
        from medtextcn.__main__ import _simple_ner

        text = "干咳一周，伴有胸闷气短"
        result = _simple_ner(text)
        symptom_entities = [e for e in result["entities"] if e["type"] == "SYMPTOM"]
        assert len(symptom_entities) > 0
        assert any("咳" in e["text"] for e in symptom_entities)


class TestNERMedicine:
    """药物实体识别测试"""

    def test_detect_metformin(self):
        """测试识别二甲双胍"""
        from medtextcn.__main__ import _simple_ner

        text = "处方：二甲双胍片0.5g，每日三次"
        result = _simple_ner(text)
        med_entities = [e for e in result["entities"] if e["type"] == "MEDICINE"]
        assert len(med_entities) > 0
        assert any("二甲双胍" in e["text"] for e in med_entities)

    def test_detect_aspirin(self):
        """测试识别阿司匹林"""
        from medtextcn.__main__ import _simple_ner

        text = "长期服用阿司匹林肠溶片100mg"
        result = _simple_ner(text)
        med_entities = [e for e in result["entities"] if e["type"] == "MEDICINE"]
        assert len(med_entities) > 0
        assert any("阿司匹林" in e["text"] for e in med_entities)

    def test_detect_multiple_medicines(self):
        """测试识别多种药物"""
        from medtextcn.__main__ import _simple_ner

        text = "给予二甲双胍和阿司匹林联合治疗"
        result = _simple_ner(text)
        med_entities = [e for e in result["entities"] if e["type"] == "MEDICINE"]
        assert len(med_entities) >= 2


class TestNERMixed:
    """混合文本测试"""

    def test_clinical_record(self):
        """测试完整病历文本"""
        from medtextcn.__main__ import _simple_ner

        text = "患者因2型糖尿病合并高血压入院，主诉头痛、乏力，给予二甲双胍和阿司匹林治疗"
        result = _simple_ner(text)

        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        symptom_entities = [e for e in result["entities"] if e["type"] == "SYMPTOM"]
        med_entities = [e for e in result["entities"] if e["type"] == "MEDICINE"]

        assert len(disease_entities) >= 2
        assert len(symptom_entities) >= 2
        assert len(med_entities) >= 2

    def test_entity_positions(self):
        """测试实体位置信息正确性"""
        from medtextcn.__main__ import _simple_ner

        text = "糖尿病是常见慢性病"
        result = _simple_ner(text)
        disease_entities = [e for e in result["entities"] if e["type"] == "DISEASE"]
        assert len(disease_entities) > 0
        entity = disease_entities[0]
        assert text[entity["start"]:entity["end"]] == entity["text"]

    def test_entities_sorted_by_position(self):
        """测试实体按位置排序"""
        from medtextcn.__main__ import _simple_ner

        text = "高血压和糖尿病是常见疾病"
        result = _simple_ner(text)
        positions = [e["start"] for e in result["entities"]]
        assert positions == sorted(positions)

    def test_empty_text(self):
        """测试空文本"""
        from medtextcn.__main__ import _simple_ner

        result = _simple_ner("")
        assert result["entities"] == []
        assert result["text"] == ""
