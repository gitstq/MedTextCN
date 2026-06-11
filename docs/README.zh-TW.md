<div align="center">

<img src="logo.jpg" alt="MedTextCN Logo" width="120" height="120">

# MedTextCN

**中文醫療文本智慧分析工具包**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](https://github.com/gitstq/MedTextCN/releases)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](https://github.com/gitstq/MedTextCN/pulls)

<p>
  <strong>面向中文醫療場景的 NLP 工具包</strong> — 實體識別、隱私脫敏、病歷結構化，一行代碼即可調用
</p>

</div>

---

## 語言版本

[简体中文](../README.md) | [English](README.en.md) | **繁體中文**

---

## 專案介紹

**MedTextCN** 是一款專為中文醫療文本場景設計的自然語言處理工具包。在醫療資訊化和智慧醫療快速發展的背景下，非結構化的中文病歷文本蘊含著豐富的臨床資訊，但同時也面臨著隱私保護和資料利用的雙重挑戰。

MedTextCN 旨在解決以下核心問題：

- **醫療實體識別**：從非結構化病歷文本中精準提取疾病、症狀、藥物、檢查、解剖部位、治療方式等醫學實體，為下游臨床決策支援、醫學知識圖譜建構提供基礎能力。
- **患者隱私保護**：自動檢測病歷中的個人身份資訊（PII），支援多種脫敏策略，幫助醫療機構在資料共享和科研利用中滿足《個人資訊保護法》（PIPL）等法規的合規要求。
- **病歷文本結構化**：將自由文本形式的病歷自動解析為標準化的 SOAP 格式（Subjective、Objective、Assessment、Plan），提升病歷資料的可用性和互操作性。

無論是醫療 AI 研發團隊、醫院資訊化部門，還是醫療資料科學從業者，MedTextCN 都能為您提供開箱即用的中文醫療文本處理能力。

---

## 核心特性

### 🏥 中文醫療 NER 引擎
內建 **831+** 醫學實體知識庫，覆蓋 6 大類別：疾病（158）、症狀（116）、藥物（175）、檢查（135）、解剖部位（163）、治療方式（84）。基於規則與詞典混合匹配策略，無需 GPU 即可實現高效的實體識別。

### 🔒 中文 PII 檢測與脫敏
支援 **8 種 PII 類型**檢測：身份證號、手機號碼、患者姓名、醫保卡號、電子郵箱、家庭地址、出生日期、就診日期。提供 **4 種脫敏模式**：遮罩（mask）、替換（replace）、雜湊（hash）、移除（remove），符合《個人資訊保護法》（PIPL）合規要求。

### 📋 病歷文本結構化
智慧解析 **9 種病歷段落類型**：主訴、現病史、既往史、個人史、家族史、體格檢查、輔助檢查、診斷、治療方案。自動輸出標準 **SOAP 格式**結構化結果，便於電子病歷系統整合。

### ✂️ 醫學增強分詞器
基於 jieba 分詞引擎進行醫學領域增強，內建醫學專業詞庫和實體優先匹配策略，有效解決醫學長詞、專業術語的分詞難題。

### ⚡ 批次處理引擎
內建並行處理框架，支援大批量病歷文本的平行處理，提供進度回呼機制，可輕鬆整合到資料處理流水線中。

### 🌐 FastAPI REST 服務
開箱即用的 REST API 服務，提供 **7 個 API 端點**，覆蓋綜合分析、實體提取、PII 檢測、文本脫敏、文本結構化、健康檢查和 API 文件等完整功能。

### 💻 CLI 命令列工具
提供 `analyze`、`serve`、`demo`、`version` 四個命令，支援從終端直接進行文本分析、啟動 API 服務、執行演示和查看版本資訊。

### 🐳 Docker 容器化部署
提供完整的 Dockerfile，支援一鍵建構和部署，簡化在伺服器和雲端環境中的部署流程。

---

## 快速開始

### 環境要求

- Python >= 3.9
- pip（Python 套件管理器）

### 安裝

```bash
pip install medtextcn
```

### 一行程式碼上手

```python
from medtextcn import analyze_text

# 一行程式碼完成綜合分析（NER + PII檢測 + 結構化）
result = analyze_text("患者張三，男，65歲，因糖尿病入院")

print(result)
```

輸出示例：

```json
{
  "entities": [
    {"text": "糖尿病", "type": "disease", "start": 12, "end": 15}
  ],
  "pii": [
    {"text": "張三", "type": "name", "start": 2, "end": 4}
  ],
  "structured": {
    "subjective": "患者張三，男，65歲，因糖尿病入院"
  }
}
```

---

## 詳細使用指南

### 1. 醫療實體識別（NER）

從醫療文本中提取疾病、症狀、藥物、檢查、解剖部位和治療方式等實體。

```python
from medtextcn import extract_entities

entities = extract_entities("高血壓合併冠心病，需做心電圖檢查")

for entity in entities:
    print(f"實體: {entity['text']}, 類型: {entity['type']}, 位置: {entity['start']}-{entity['end']}")
```

輸出：

```
實體: 高血壓, 類型: disease, 位置: 0-3
實體: 冠心病, 類型: disease, 位置: 4-7
實體: 心電圖, 類型: examination, 位置: 10-13
```

**支援的實體類型：**

| 類型 | 標籤 | 內建數量 | 範例 |
|------|------|----------|------|
| 疾病 | `disease` | 158 | 糖尿病、高血壓、冠心病 |
| 症狀 | `symptom` | 116 | 頭痛、發熱、咳嗽 |
| 藥物 | `drug` | 175 | 阿莫西林、二甲雙胍 |
| 檢查 | `examination` | 135 | 血常規、心電圖、CT |
| 解剖部位 | `anatomy` | 163 | 心臟、肝臟、左肺 |
| 治療方式 | `treatment` | 84 | 手術、輸液、透析 |

### 2. PII 檢測與脫敏

#### PII 檢測

```python
from medtextcn import detect_pii

pii_results = detect_pii("患者李四，身份證號110101199003076039，手機號13800138000")

for item in pii_results:
    print(f"類型: {item['type']}, 內容: {item['text']}")
```

輸出：

```
類型: name, 內容: 李四
類型: id_card, 內容: 110101199003076039
類型: phone, 內容: 13800138000
```

#### 文本脫敏

```python
from medtextcn import deidentify_text

# 遮罩模式（預設）
safe = deidentify_text("患者王五，手機號15098765432", mode="mask")
print(safe)
# 輸出: 患者王*，手機號150****5432

# 替換模式
safe = deidentify_text("患者王五，手機號15098765432", mode="replace")
print(safe)
# 輸出: 患者[患者姓名]，手機號[手機號碼]

# 雜湊模式
safe = deidentify_text("患者王五，手機號15098765432", mode="hash")
print(safe)
# 輸出: 患者a3f2e1...，手機號7b8c9d...

# 移除模式
safe = deidentify_text("患者王五，手機號15098765432", mode="remove")
print(safe)
# 輸出: 患者，手機號
```

**支援的 PII 類型：**

| 類型 | 標籤 | 說明 |
|------|------|------|
| 患者姓名 | `name` | 中文姓名識別 |
| 身份證號 | `id_card` | 18位身份證號碼 |
| 手機號碼 | `phone` | 11位手機號碼 |
| 醫保卡號 | `medical_card` | 醫保卡編號 |
| 電子郵箱 | `email` | 郵箱地址 |
| 家庭地址 | `address` | 中文地址資訊 |
| 出生日期 | `birth_date` | 出生日期 |
| 就診日期 | `visit_date` | 就診/入院日期 |

### 3. 病歷文本結構化

將自由文本病歷解析為標準 SOAP 格式。

```python
from medtextcn import structure_text

text = """主訴：反覆咳嗽3天。
現病史：3天前受涼後出現咳嗽，伴白色稀痰，無發熱。
既往史：高血壓病史5年，口服降壓藥控制。
體格檢查：體溫36.5℃，雙肺呼吸音粗。
診斷：急性支氣管炎。
治療方案：抗感染治療，對症處理。"""

structured = structure_text(text)
print(structured)
```

輸出：

```json
{
  "subjective": {
    "chief_complaint": "反覆咳嗽3天。",
    "present_illness": "3天前受涼後出現咳嗽，伴白色稀痰，無發熱。",
    "past_history": "高血壓病史5年，口服降壓藥控制。"
  },
  "objective": {
    "physical_exam": "體溫36.5℃，雙肺呼吸音粗。"
  },
  "assessment": {
    "diagnosis": "急性支氣管炎。"
  },
  "plan": {
    "treatment_plan": "抗感染治療，對症處理。"
  }
}
```

### 4. 醫學增強分詞

```python
from medtextcn import tokenize

tokens = tokenize("患者因急性心肌梗塞入院，需行冠脈造影檢查")
print(tokens)
# 輸出: ['患者', '因', '急性心肌梗塞', '入院', '，', '需', '行', '冠脈造影', '檢查']
```

### 5. 批次處理

```python
from medtextcn import batch_analyze

texts = [
    "患者張三，男，65歲，因糖尿病入院",
    "患者李四，女，45歲，高血壓合併冠心病",
    "患者王五，男，72歲，慢性阻塞性肺疾病急性加重",
]

results = batch_analyze(texts, max_workers=4, progress_callback=lambda i, n: print(f"進度: {i}/{n}"))
```

### 6. FastAPI REST 服務

#### 啟動服務

```bash
medtextcn serve --host 0.0.0.0 --port 8080
```

#### API 端點

| 方法 | 路徑 | 說明 |
|------|------|------|
| POST | `/api/v1/analyze` | 綜合文本分析 |
| POST | `/api/v1/entities` | 實體提取 |
| POST | `/api/v1/pii/detect` | PII 檢測 |
| POST | `/api/v1/pii/deidentify` | 文本脫敏 |
| POST | `/api/v1/structure` | 文本結構化 |
| GET | `/api/v1/health` | 健康檢查 |
| GET | `/docs` | API 文件（Swagger UI） |

#### 請求範例

```bash
# 綜合分析
curl -X POST http://localhost:8080/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "患者張三，男，65歲，因糖尿病入院"}'

# 實體提取
curl -X POST http://localhost:8080/api/v1/entities \
  -H "Content-Type: application/json" \
  -d '{"text": "高血壓合併冠心病，需做心電圖檢查"}'

# PII 檢測
curl -X POST http://localhost:8080/api/v1/pii/detect \
  -H "Content-Type: application/json" \
  -d '{"text": "患者李四，身份證號110101199003076039"}'

# 文本脫敏
curl -X POST http://localhost:8080/api/v1/pii/deidentify \
  -H "Content-Type: application/json" \
  -d '{"text": "患者王五，手機號15098765432", "mode": "mask"}'
```

### 7. CLI 命令列工具

```bash
# 文本分析
medtextcn analyze "患者張三，男，65歲，因糖尿病入院"

# 啟動 API 服務
medtextcn serve --host 0.0.0.0 --port 8080

# 執行演示
medtextcn demo

# 查看版本
medtextcn version
```

### 8. Docker 部署

```bash
# 建構映像
docker build -t medtextcn .

# 執行容器
docker run -p 8080:8080 medtextcn

# 背景執行
docker run -d --name medtextcn-server -p 8080:8080 medtextcn
```

---

## 技術架構

MedTextCN 採用分層模組化架構設計，各模組職責清晰、鬆耦合，便於獨立使用和擴展。

```
┌─────────────────────────────────────────────────────────┐
│                    接入層 (Access Layer)                  │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │ CLI 命令 │  │ FastAPI REST │  │  Python SDK (API) │  │
│  └────┬─────┘  └──────┬───────┘  └─────────┬─────────┘  │
├───────┴───────────────┴───────────────────┴─────────────┤
│                   服務層 (Service Layer)                   │
│  ┌────────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │ 綜合分析器 │ │ 批次引擎 │ │ 脫敏引擎 │ │ 結構化引擎│  │
│  └─────┬──────┘ └────┬─────┘ └────┬─────┘ └─────┬─────┘  │
├────────┴──────────────┴───────────┴─────────────┴───────┤
│                   核心層 (Core Layer)                      │
│  ┌────────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │ NER 引擎  │ │ PII 檢測 │ │ 分詞引擎 │ │ 段落解析器│  │
│  └─────┬──────┘ └────┬─────┘ └────┬─────┘ └─────┬─────┘  │
├────────┴──────────────┴───────────┴─────────────┴───────┤
│                   資料層 (Data Layer)                       │
│  ┌────────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │ 醫學實體庫 │ │ PII 規則 │ │ 醫學詞庫 │ │ 段落模板庫│  │
│  │  (831+)   │ │  (8類)   │ │ (jieba+) │ │  (9類)    │  │
│  └────────────┘ └──────────┘ └──────────┘ └───────────┘  │
└─────────────────────────────────────────────────────────┘
```

**模組說明：**

| 模組 | 職責 | 關鍵技術 |
|------|------|----------|
| NER 引擎 | 醫學實體識別 | 詞典匹配 + 規則引擎 |
| PII 檢測 | 個人資訊檢測 | 正規表示式 + 上下文分析 |
| 分詞引擎 | 醫學文本分詞 | jieba + 醫學詞庫增強 |
| 段落解析器 | 病歷段落分類 | 模式匹配 + 關鍵詞提取 |
| 脫敏引擎 | 文本脫敏處理 | 多策略脫敏管線 |
| 結構化引擎 | SOAP 格式輸出 | 段落分類 + 欄位映射 |
| 批次引擎 | 並行批次處理 | ThreadPoolExecutor |
| REST 服務 | HTTP API | FastAPI + Pydantic |

---

## 專案結構

```
medtextcn/
├── docs/
│   ├── logo.jpg                  # 專案 Logo
│   ├── README.en.md              # 英文版 README
│   └── README.zh-TW.md           # 繁體中文版 README
├── medtextcn/
│   ├── __init__.py               # 套件入口，匯出公共 API
│   ├── cli.py                    # CLI 命令列工具
│   ├── api/
│   │   ├── __init__.py
│   │   ├── app.py                # FastAPI 應用
│   │   ├── routes.py             # API 路由定義
│   │   └── schemas.py            # Pydantic 資料模型
│   ├── core/
│   │   ├── __init__.py
│   │   ├── ner.py                # NER 實體識別引擎
│   │   ├── pii.py                # PII 檢測引擎
│   │   ├── tokenizer.py          # 醫學增強分詞器
│   │   └── parser.py             # 病歷段落解析器
│   ├── services/
│   │   ├── __init__.py
│   │   ├── analyzer.py           # 綜合分析服務
│   │   ├── deidentifier.py       # 脫敏服務
│   │   ├── structurer.py         # 結構化服務
│   │   └── batch.py              # 批次處理引擎
│   └── data/
│       ├── entities/             # 醫學實體詞典
│       │   ├── diseases.json     # 疾病實體 (158)
│       │   ├── symptoms.json     # 症狀實體 (116)
│       │   ├── drugs.json        # 藥物實體 (175)
│       │   ├── examinations.json  # 檢查實體 (135)
│       │   ├── anatomy.json      # 解剖部位 (163)
│       │   └── treatments.json   # 治療方式 (84)
│       ├── pii_patterns.json     # PII 檢測規則
│       ├── section_patterns.json # 段落分類規則
│       └── medical_words.txt    # 醫學分詞詞庫
├── tests/
│   ├── test_ner.py               # NER 引擎測試
│   ├── test_pii.py               # PII 檢測測試
│   ├── test_deidentify.py        # 脫敏功能測試
│   ├── test_structure.py         # 結構化測試
│   ├── test_tokenizer.py         # 分詞器測試
│   └── test_api.py               # API 介面測試
├── Dockerfile                     # Docker 建構檔案
├── setup.py                      # 套件安裝配置
├── pyproject.toml                # 專案元資料
├── README.md                     # 專案說明
├── CONTRIBUTING.md               # 貢獻指南
├── LICENSE                       # MIT 開源協議
└── .github/
    └── workflows/
        └── ci.yml                # CI/CD 配置
```

---

## 開發指南

### 環境搭建

```bash
# 複製倉庫
git clone https://github.com/gitstq/MedTextCN.git
cd MedTextCN

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安裝開發依賴
pip install -e ".[dev]"

# 安裝專案
pip install -e .
```

### 執行測試

```bash
# 執行全部測試
pytest tests/ -v

# 執行特定模組測試
pytest tests/test_ner.py -v
pytest tests/test_pii.py -v

# 查看測試覆蓋率
pytest tests/ --cov=medtextcn --cov-report=html
```

### 程式碼規範

```bash
# 程式碼格式化
black medtextcn/ tests/

# 程式碼檢查
flake8 medtextcn/ tests/

# 匯入排序
isort medtextcn/ tests/
```

---

## 路線圖

### v1.1 — 增強與優化（計畫中）
- 擴展醫學實體庫至 2000+ 實體
- 新增手術記錄、護理記錄等段落類型解析
- 支援自訂實體詞典載入
- 效能優化：大文本處理速度提升 50%

### v1.2 — 模型整合（規劃中）
- 整合預訓練中文醫療語言模型（如 cBLUE、CMeKG）
- 提供 BERT/BiLSTM-CRF 模型推理介面
- 支援模型微調與自訂訓練流水線
- 實體識別 F1 值提升至 90%+

### v2.0 — 平台化（遠期規劃）
- 醫學知識圖譜建構工具
- 多模態支援（影像報告、檢驗報告）
- 臨床決策支援（CDS）基礎介面
- 分散式部署與高可用架構
- Web 可視化管理介面

---

## 貢獻指南

我們歡迎並感謝任何形式的貢獻！無論是提交 Bug 報告、改進文件，還是提交程式碼 Pull Request。

請閱讀 [貢獻指南](../CONTRIBUTING.md) 了解詳細的貢獻流程和規範。

**快速貢獻流程：**

1. Fork 本倉庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 建立 Pull Request

---

## 開源協議

本專案基於 [MIT License](https://opensource.org/licenses/MIT) 開源。

```
MIT License

Copyright (c) 2024 gitstq (琦琦)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 致謝

MedTextCN 的開發得益於以下優秀開源專案和技術社群的支援：

- **[jieba](https://github.com/fxsjy/jieba)** — 結巴中文分詞，MedTextCN 醫學分詞器的底層引擎
- **[FastAPI](https://fastapi.tiangolo.com/)** — 高效能 Python Web 框架，為 REST API 提供基礎支撐
- **[Pydantic](https://pydantic-docs.helpmanual.io/)** — 資料驗證與序列化，確保 API 資料一致性
- **[cBLUE](https://github.com/CBLUEbenchmark/CBLUE)** — 中文醫學語言理解基準，為模型評估提供參考
- **[CMeKG](https://mp.weixin.qq.com/s/6UqY3E0HdQ5sP6bGDZwE6A)** — 中文醫學知識圖譜，實體庫建構的重要參考
- **[PyPI](https://pypi.org/)** — Python 套件索引，MedTextCN 的分發平台

感謝所有為中文醫療 NLP 領域做出貢獻的研究者和開發者。

---

<div align="center">

**MedTextCN** — 讓中文醫療文本分析更簡單

Made with ❤️ by [gitstq (琦琦)](https://github.com/gitstq)

</div>
