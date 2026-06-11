# -*- coding: utf-8 -*-
"""
MedTextCN PII（个人隐私信息检测）模块测试
"""

import pytest


class TestPIIIDCard:
    """身份证号检测测试"""

    def test_detect_valid_id_card(self):
        """测试检测合法身份证号"""
        from medtextcn.__main__ import _simple_pii

        text = "身份证号110101199001011234"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 1
        assert id_entities[0]["text"] == "110101199001011234"

    def test_detect_id_card_with_x_suffix(self):
        """测试检测以X结尾的身份证号"""
        from medtextcn.__main__ import _simple_pii

        text = "身份证号11010119900101123X"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 1

    def test_detect_id_card_with_lowercase_x(self):
        """测试检测以x结尾的身份证号"""
        from medtextcn.__main__ import _simple_pii

        text = "身份证号11010119900101123x"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 1

    def test_no_false_positive_short_number(self):
        """测试短数字不被误识别为身份证号"""
        from medtextcn.__main__ import _simple_pii

        text = "编号12345"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 0


class TestPIIPhone:
    """手机号检测测试"""

    def test_detect_valid_phone(self):
        """测试检测合法手机号"""
        from medtextcn.__main__ import _simple_pii

        text = "联系电话13800138000"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 1
        assert phone_entities[0]["text"] == "13800138000"

    def test_detect_phone_in_context(self):
        """测试在上下文中检测手机号"""
        from medtextcn.__main__ import _simple_pii

        text = "患者手机号13912345678，请及时联系"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 1

    def test_detect_multiple_phones(self):
        """测试检测多个手机号"""
        from medtextcn.__main__ import _simple_pii

        text = "联系电话13800138000和13912345678"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 2

    def test_no_false_positive_short_number(self):
        """测试短数字不被误识别为手机号"""
        from medtextcn.__main__ import _simple_pii

        text = "房间号1234"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 0

    def test_no_false_positive_landline(self):
        """测试座机号不被误识别"""
        from medtextcn.__main__ import _simple_pii

        text = "座机010-12345678"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 0


class TestPIIName:
    """姓名检测测试"""

    def test_detect_name_with_title(self):
        """测试检测带称谓的姓名"""
        from medtextcn.__main__ import _simple_pii

        text = "张三先生今天来就诊"
        result = _simple_pii(text)
        name_entities = [e for e in result["entities"] if e["type"] == "NAME"]
        assert len(name_entities) == 1
        assert name_entities[0]["text"] == "张三"

    def test_detect_name_female(self):
        """测试检测女性称谓的姓名"""
        from medtextcn.__main__ import _simple_pii

        text = "李四女士预约了下午的门诊"
        result = _simple_pii(text)
        name_entities = [e for e in result["entities"] if e["type"] == "NAME"]
        assert len(name_entities) == 1
        assert name_entities[0]["text"] == "李四"

    def test_no_false_positive_without_title(self):
        """测试无称谓时不误识别"""
        from medtextcn.__main__ import _simple_pii

        text = "张三今天来就诊"
        result = _simple_pii(text)
        name_entities = [e for e in result["entities"] if e["type"] == "NAME"]
        assert len(name_entities) == 0


class TestPIIMasking:
    """脱敏功能测试"""

    def test_id_card_masking(self):
        """测试身份证号脱敏"""
        from medtextcn.__main__ import _simple_pii

        text = "身份证号110101199001011234"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 1
        masked = id_entities[0]["masked"]
        # 前6位保留，中间8位星号，后4位保留
        assert masked.startswith("110101")
        assert masked.endswith("1234")
        assert "********" in masked

    def test_phone_masking(self):
        """测试手机号脱敏"""
        from medtextcn.__main__ import _simple_pii

        text = "联系电话13800138000"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 1
        masked = phone_entities[0]["masked"]
        # 前3位保留，中间4位星号，后4位保留
        assert masked.startswith("138")
        assert masked.endswith("8000")
        assert "****" in masked

    def test_name_masking(self):
        """测试姓名脱敏"""
        from medtextcn.__main__ import _simple_pii

        text = "张三先生来就诊"
        result = _simple_pii(text)
        name_entities = [e for e in result["entities"] if e["type"] == "NAME"]
        assert len(name_entities) == 1
        masked = name_entities[0]["masked"]
        # 姓氏保留，名字用星号
        assert masked.startswith("张")
        assert "*" in masked

    def test_masked_length_matches(self):
        """测试脱敏后长度与原文一致"""
        from medtextcn.__main__ import _simple_pii

        text = "联系电话13800138000"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 1
        assert len(phone_entities[0]["masked"]) == len(phone_entities[0]["text"])


class TestPIIMixed:
    """混合文本测试"""

    def test_mixed_pii_detection(self):
        """测试同时检测多种PII"""
        from medtextcn.__main__ import _simple_pii

        text = "张三先生，身份证号110101199001011234，联系电话13800138000"
        result = _simple_pii(text)
        assert len(result["entities"]) >= 3

    def test_entity_positions(self):
        """测试PII实体位置信息正确性"""
        from medtextcn.__main__ import _simple_pii

        text = "联系电话13800138000"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 1
        entity = phone_entities[0]
        assert text[entity["start"]:entity["end"]] == entity["text"]

    def test_entities_sorted_by_position(self):
        """测试实体按位置排序"""
        from medtextcn.__main__ import _simple_pii

        text = "张三先生的电话13800138000"
        result = _simple_pii(text)
        positions = [e["start"] for e in result["entities"]]
        assert positions == sorted(positions)

    def test_empty_text(self):
        """测试空文本"""
        from medtextcn.__main__ import _simple_pii

        result = _simple_pii("")
        assert result["entities"] == []
        assert result["text"] == ""
