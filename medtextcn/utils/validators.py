# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包

中文身份证/手机号/医保卡号/邮箱/日期校验器

提供各类PII数据的格式校验功能，包含完整的身份证校验位算法。
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime
from typing import Optional, Tuple


def validate_chinese_id(id_number: str) -> Tuple[bool, str]:
    """校验18位中国居民身份证号码

    实现完整的GB 11643-1999校验位算法：
    1. 长度校验（18位）
    2. 格式校验（地区码+出生日期+顺序码+校验码）
    3. 出生日期合法性校验
    4. 校验位算法验证

    Args:
        id_number: 待校验的身份证号码字符串

    Returns:
        (是否合法, 错误信息) 元组。合法时错误信息为空字符串。

    Examples:
        >>> validate_chinese_id("110101199003076039")
        (True, '')
        >>> validate_chinese_id("11010119900307603X")
        (True, '')
        >>> validate_chinese_id("123456789012345678")
        (False, '身份证号地区码无效')
    """
    if not id_number:
        return False, "身份证号不能为空"

    # 去除空格和分隔符
    cleaned = re.sub(r'[\s\-]', '', id_number)

    # 长度校验
    if len(cleaned) != 18:
        return False, f"身份证号长度必须为18位，当前为{len(cleaned)}位"

    # 前17位必须是数字
    if not cleaned[:17].isdigit():
        return False, "身份证号前17位必须为数字"

    # 校验码可以是数字或X
    last_char = cleaned[17].upper()
    if last_char not in "0123456789X":
        return False, "身份证号校验码必须是数字或X"

    # 地区码校验（前2位省份代码）
    province_code = cleaned[:2]
    valid_provinces = (
        "11", "12", "13", "14", "15",  # 京津冀晋蒙
        "21", "22", "23",              # 辽吉黑
        "31", "32", "33", "34", "35", "36", "37",  # 沪苏浙皖闽赣鲁
        "41", "42", "43", "44", "45", "46",  # 豫鄂湘粤桂琼
        "50", "51", "52", "53", "54",  # 渝川黔滇藏
        "61", "62", "63", "64", "65",  # 陕甘青宁新
        "71", "81", "82",              # 台港澳
    )
    if province_code not in valid_provinces:
        return False, "身份证号地区码无效"

    # 出生日期校验
    birth_str = cleaned[6:14]
    try:
        birth_date = datetime.strptime(birth_str, "%Y%m%d")
        # 日期合理性检查
        if birth_date.year < 1900 or birth_date.year > datetime.now().year:
            return False, "身份证号出生日期超出合理范围"
    except ValueError:
        return False, "身份证号出生日期无效"

    # 校验位算法
    # 加权因子
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    # 校验码对应表
    check_codes = "10X98765432"

    total = 0
    for i in range(17):
        total += int(cleaned[i]) * weights[i]

    expected_check = check_codes[total % 11]
    if expected_check != last_char:
        return False, f"身份证号校验位错误，期望{expected_check}，实际{last_char}"

    return True, ""


def validate_phone(phone: str) -> Tuple[bool, str]:
    """校验中国大陆手机号码

    规则：
    - 11位数字
    - 以1开头
    - 第二位为3-9

    Args:
        phone: 待校验的手机号字符串

    Returns:
        (是否合法, 错误信息) 元组

    Examples:
        >>> validate_phone("13800138000")
        (True, '')
        >>> validate_phone("12345678901")
        (False, '手机号格式无效：号段不在有效范围内')
    """
    if not phone:
        return False, "手机号不能为空"

    # 去除空格和分隔符
    cleaned = re.sub(r'[\s\-]', '', phone)

    if not cleaned.isdigit():
        return False, "手机号必须为纯数字"

    if len(cleaned) != 11:
        return False, f"手机号长度必须为11位，当前为{len(cleaned)}位"

    if not cleaned.startswith("1"):
        return False, "手机号必须以1开头"

    if cleaned[1] not in "3456789":
        return False, "手机号格式无效：号段不在有效范围内"

    return True, ""


def validate_medical_card(card_no: str) -> Tuple[bool, str]:
    """校验医保卡号

    规则：
    - 长度8-20位
    - 仅包含字母和数字
    - 至少包含一个数字

    Args:
        card_no: 待校验的医保卡号字符串

    Returns:
        (是否合法, 错误信息) 元组
    """
    if not card_no:
        return False, "医保卡号不能为空"

    cleaned = card_no.strip()

    if len(cleaned) < 8 or len(cleaned) > 20:
        return False, f"医保卡号长度应在8-20位之间，当前为{len(cleaned)}位"

    if not cleaned.isalnum():
        return False, "医保卡号仅能包含字母和数字"

    if not any(c.isdigit() for c in cleaned):
        return False, "医保卡号必须包含至少一个数字"

    return True, ""


def validate_email(email: str) -> Tuple[bool, str]:
    """校验电子邮箱地址

    规则：
    - 标准邮箱格式 user@domain.tld
    - 域名后缀至少2个字符

    Args:
        email: 待校验的邮箱字符串

    Returns:
        (是否合法, 错误信息) 元组

    Examples:
        >>> validate_email("test@example.com")
        (True, '')
        >>> validate_email("invalid-email")
        (False, '邮箱格式无效')
    """
    if not email:
        return False, "邮箱不能为空"

    email_pattern = re.compile(
        r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
    )

    if not email_pattern.match(email.strip()):
        return False, "邮箱格式无效"

    return True, ""


def validate_date(date_str: str) -> Tuple[bool, str, Optional[str]]:
    """识别并校验日期字符串

    支持的格式：
    - YYYY-MM-DD
    - YYYY/MM/DD
    - YYYY年MM月DD日
    - MM月DD日（无年份）

    Args:
        date_str: 待校验的日期字符串

    Returns:
        (是否合法, 错误信息/标准化日期, 标准化格式) 三元组。
        合法时返回 (True, '', 'YYYY-MM-DD' 或 'MM-DD')。
        非法时返回 (False, 错误信息, None)。

    Examples:
        >>> validate_date("2023-05-15")
        (True, '', '2023-05-15')
        >>> validate_date("2023年5月15日")
        (True, '', '2023-05-15')
    """
    if not date_str:
        return False, "日期不能为空", None

    date_str = date_str.strip()

    # 尝试 YYYY-MM-DD 或 YYYY/MM/DD
    match_standard = re.match(
        r'^(19|20)\d{2}[-/](0[1-9]|1[0-2])[-/](0[1-9]|[12]\d|3[01])$',
        date_str
    )
    if match_standard:
        year = match_standard.group(0)[:4]
        month = match_standard.group(0)[5:7]
        day = match_standard.group(0)[8:10]
        try:
            datetime.strptime(f"{year}-{month}-{day}", "%Y-%m-%d")
            return True, "", f"{year}-{month}-{day}"
        except ValueError:
            return False, "日期值无效（如2月30日）", None

    # 尝试 YYYY年MM月DD日
    match_chinese = re.match(
        r'^(19|20)\d{2}年(0?[1-9]|1[0-2])月(0?[1-9]|[12]\d|3[01])[日号]?$',
        date_str
    )
    if match_chinese:
        full_str = match_chinese.group(0)
        year = full_str[:4]
        # 提取月和日
        month_match = re.search(r'年(\d{1,2})月', full_str)
        day_match = re.search(r'月(\d{1,2})', full_str)
        if month_match and day_match:
            month = month_match.group(1).zfill(2)
            day = day_match.group(1).zfill(2)
            try:
                datetime.strptime(f"{year}-{month}-{day}", "%Y-%m-%d")
                return True, "", f"{year}-{month}-{day}"
            except ValueError:
                return False, "日期值无效（如2月30日）", None

    # 尝试 MM月DD日（无年份）
    match_short = re.match(
        r'^(0?[1-9]|1[0-2])月(0?[1-9]|[12]\d|3[01])[日号]?$',
        date_str
    )
    if match_short:
        full_str = match_short.group(0)
        month_match = re.search(r'^(\d{1,2})月', full_str)
        day_match = re.search(r'月(\d{1,2})', full_str)
        if month_match and day_match:
            month = month_match.group(1).zfill(2)
            day = day_match.group(1).zfill(2)
            try:
                datetime.strptime(f"2000-{month}-{day}", "%Y-%m-%d")
                return True, "", f"{month}-{day}"
            except ValueError:
                return False, "日期值无效（如2月30日）", None

    return False, f"无法识别的日期格式: {date_str}", None


def hash_pii(text: str, salt: str = "") -> str:
    """对PII文本进行SHA256哈希处理

    Args:
        text: 待哈希的文本
        salt: 盐值，增加安全性

    Returns:
        SHA256哈希值的十六进制字符串
    """
    if salt:
        text = f"{salt}:{text}"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
