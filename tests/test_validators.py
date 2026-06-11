# -*- coding: utf-8 -*-
"""
MedTextCN 校验器模块测试
"""

import pytest


class TestIDCardValidator:
    """身份证号校验测试"""

    def test_valid_id_card_18_digits(self):
        """测试合法18位身份证号格式"""
        import re

        id_number = "110101199001011234"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is not None

    def test_valid_id_card_with_x(self):
        """测试以X结尾的合法身份证号格式"""
        import re

        id_number = "11010119900101123X"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is not None

    def test_invalid_id_card_too_short(self):
        """测试过短的身份证号被拒绝"""
        import re

        id_number = "11010119900101"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is None

    def test_invalid_id_card_wrong_region(self):
        """测试地区码为0的身份证号被拒绝"""
        import re

        id_number = "000000199001011234"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is None

    def test_invalid_id_card_wrong_month(self):
        """测试月份为13的身份证号被拒绝"""
        import re

        id_number = "110101199013011234"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is None

    def test_invalid_id_card_wrong_day(self):
        """测试日期为32的身份证号被拒绝"""
        import re

        id_number = "110101199001321234"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is None

    def test_invalid_id_card_contains_letters(self):
        """测试包含非法字母的身份证号被拒绝"""
        import re

        id_number = "11010119900101ABCD"
        pattern = r'^[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
        assert re.match(pattern, id_number) is None


class TestPhoneValidator:
    """手机号校验测试"""

    def test_valid_phone_13x(self):
        """测试合法13x号段手机号"""
        import re

        phone = "13800138000"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is not None

    def test_valid_phone_15x(self):
        """测试合法15x号段手机号"""
        import re

        phone = "15012345678"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is not None

    def test_valid_phone_18x(self):
        """测试合法18x号段手机号"""
        import re

        phone = "18612345678"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is not None

    def test_invalid_phone_12x(self):
        """测试12x号段手机号被拒绝"""
        import re

        phone = "12800138000"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is None

    def test_invalid_phone_too_short(self):
        """测试过短手机号被拒绝"""
        import re

        phone = "1380013800"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is None

    def test_invalid_phone_too_long(self):
        """测试过长手机号被拒绝"""
        import re

        phone = "138001380001"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is None

    def test_invalid_phone_starts_with_0(self):
        """测试以0开头的号码被拒绝"""
        import re

        phone = "03800138000"
        pattern = r'^1[3-9]\d{9}$'
        assert re.match(pattern, phone) is None


class TestValidatorIntegration:
    """校验器集成测试"""

    def test_pii_detector_uses_valid_patterns(self):
        """测试PII检测器使用的正则表达式能正确匹配合法号码"""
        from medtextcn.__main__ import _simple_pii

        # 合法身份证号
        text = "身份证号110101199001011234"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 1

        # 合法手机号
        text = "电话13800138000"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 1

    def test_pii_detector_rejects_invalid_patterns(self):
        """测试PII检测器不会匹配不合法的号码"""
        from medtextcn.__main__ import _simple_pii

        # 不合法的身份证号（月份13）
        text = "编号000000199013011234"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        assert len(id_entities) == 0

        # 不合法的手机号（12开头）
        text = "电话12800138000"
        result = _simple_pii(text)
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(phone_entities) == 0

    def test_boundary_case_17_digits(self):
        """测试17位数字边界情况"""
        from medtextcn.__main__ import _simple_pii

        text = "编号12345678901234567"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(id_entities) == 0
        assert len(phone_entities) == 0

    def test_boundary_case_19_digits(self):
        """测试19位数字边界情况"""
        from medtextcn.__main__ import _simple_pii

        text = "编号1234567890123456789"
        result = _simple_pii(text)
        id_entities = [e for e in result["entities"] if e["type"] == "ID_CARD"]
        phone_entities = [e for e in result["entities"] if e["type"] == "PHONE"]
        assert len(id_entities) == 0
        assert len(phone_entities) == 0
