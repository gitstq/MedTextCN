#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MedTextCN - 中文医疗文本智能分析工具包
Chinese Medical Text Intelligence Toolkit

安装配置文件
"""

from setuptools import setup, find_packages

setup(
    name="medtextcn",
    version="1.0.0",
    description="中文医疗文本智能分析工具包 - Chinese Medical Text Intelligence Toolkit",
    long_description=open("README.md", encoding="utf-8").read() if True else "",
    long_description_content_type="text/markdown",
    author="gitstq",
    author_email="",
    url="https://github.com/gitstq/medtextcn",
    license="MIT",
    python_requires=">=3.9",
    packages=find_packages(exclude=["tests*", "docs*", "examples*"]),
    include_package_data=True,
    install_requires=[
        "jieba>=0.42.1",
        "faker>=22.0.0",
        "fastapi>=0.110.0",
        "uvicorn[standard]>=0.29.0",
        "pydantic>=2.0.0",
        "rich>=13.0.0",
        "click>=8.1.0",
        "opencc-python-reimplemented>=0.1.7",
    ],
    extras_require={
        "torch": [
            "transformers>=4.30.0",
            "torch>=2.0.0",
        ],
        "dev": [
            "pytest>=7.0.0",
            "flake8>=6.0.0",
            "black>=23.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "medtextcn=medtextcn.__main__:cli",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Text Processing :: Linguistic",
        "Natural Language :: Chinese (Simplified)",
    ],
    zip_safe=False,
)
