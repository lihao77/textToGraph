# textToGraph - 灾害知识图谱处理管道

中文文档 | [English](README.md)

## 项目简介

textToGraph 是一个专为洪涝灾害领域设计的知识图谱构建系统。该项目利用大语言模型（LLM）从灾害文档中精确提取实体、状态和关系，并将结构化数据存储到 Neo4j 图数据库中，实现灾害演化过程的可视化和分析。

## 主要功能

1. **文档智能解析** (`get_json.py`) - 使用 LLM 从灾害文档中提取结构化 JSON 数据
2. **批量验证** (`batch_validate_results.py`) - 验证输出文件的结构完整性和格式正确性
3. **精度评估** (`precision_evaluation.py`) - 与标准数据对比，评估提取的准确率和召回率
4. **空间数据存储** (`spatial_data_storage.py`) - 将验证后的数据导入 Neo4j 并构建空间知识图谱
5. **完整流水线** (`run_pipeline.py`) - 一键执行完整的处理流程

## 技术架构

- **LLM 模型**: DeepSeek Reasoner（支持推理链）
- **图数据库**: Neo4j
- **核心依赖**: 
  - [`llmjson`](https://github.com/lihao77/llmjson) - 文档处理库
  - [`json2graph-for-review`](https://github.com/lihao77/json2graph-for-review) - 图谱构建工具

## 目录结构

```
textToGraph/
├── config.example.json              # LLM 配置文件模板
├── config.json                      # LLM 配置文件（需自行创建，已在 .gitignore 中）
├── template.json                    # 信息提取模板
├── get_json.py                      # 文档提取脚本
├── batch_validate_results.py       # 批量验证脚本
├── precision_evaluation.py         # 精度评估脚本
├── spatial_data_storage.py         # 数据存储脚本
├── run_pipeline.py                 # 完整流水线脚本
├── data/                           # 数据目录
├── logs/                           # 日志目录
├── llmjson/                        # 文档处理库（Git 子模块）
└── json2graph-for-review/          # 图谱构建工具（Git 子模块）
```

## 快速开始

### 1. 克隆项目

```bash
# 克隆主项目
git clone https://github.com/lihao77/textToGraph.git
cd textToGraph
```

### 2. 安装 Neo4j 数据库

#### 安装 Neo4j

从 [Neo4j 下载中心](https://neo4j.com/download/) 下载并安装 Neo4j 社区版或企业版。

**推荐版本**: Neo4j 4.x 或 5.x

#### 安装必需插件

本项目需要以下 Neo4j 插件：

1. **APOC (Awesome Procedures on Cypher)**
   - 为 Neo4j 提供扩展的过程和函数
   - 下载地址：[APOC Releases](https://github.com/neo4j-contrib/neo4j-apoc-procedures/releases)
   - 安装方法：将 `apoc-*.jar` 文件放入 Neo4j 安装目录的 `plugins/` 文件夹

2. **Neo4j Spatial**
   - 为地理信息提供空间数据支持
   - 下载地址：[Neo4j Spatial Releases](https://github.com/neo4j-contrib/spatial/releases)
   - 安装方法：将 `neo4j-spatial-*.jar` 文件放入 Neo4j 安装目录的 `plugins/` 文件夹

#### 配置 Neo4j

编辑 `neo4j.conf` 文件以启用 APOC 和 Spatial：

```
# 取消注释以允许 APOC 和 Spatial 过程
dbms.security.procedures.unrestricted=apoc.*,spatial.*
dbms.security.procedures.allowlist=apoc.*,spatial.*
```

配置完成后，重启 Neo4j 服务。

### 3. 克隆并安装依赖子模块

```bash
# 克隆 llmjson 子模块
download from https://anonymous.4open.science/r/llmjson-5B6F
cd llmjson
pip install -e .
cd ..

# 克隆 json2graph-for-review 子模块
download from https://anonymous.4open.science/r/json2graph-for-review-BC01
cd json2graph-for-review
pip install -e .
cd ..

# 安装其他项目依赖（如果有 requirements.txt）
# pip install -r requirements.txt
```

### 4. 配置 API

复制配置文件模板并设置 DeepSeek API 密钥：

```bash
cp config.example.json config.json
```

然后编辑 `config.json` 文件，将 `your-api-key-here` 替换为您的实际 API 密钥：

```json
{
  "llm": {
    "api_key": "your-api-key-here",
    "base_url": "https://api.deepseek.com/v1",
    "model": "deepseek-reasoner"
  }
}
```

> **⚠️ 安全提示**: `config.json` 包含敏感信息（API 密钥），已在 `.gitignore` 中排除，请勿将其提交到版本控制系统。

### 5. 运行完整流水线

```bash
python run_pipeline.py
```

或者单独运行各个步骤：

```bash
# 步骤1：提取数据
python get_json.py

# 步骤2：验证结果
python batch_validate_results.py

# 步骤3：评估精度
python precision_evaluation.py

# 步骤4：存储到 Neo4j
python spatial_data_storage.py
```

## 数据格式

### 输入
- 原始灾害文档（PDF、Word、文本等）
- 存放在 `data/` 目录下

### 输出
- JSON 格式的结构化数据，包含：
  - **基础实体**: 事件、地点、设施
  - **状态实体**: 独立状态、联合状态
  - **状态关系**: 导致、间接导致、触发

## 知识图谱实体定义

### 基础实体

| 实体类型 | 说明 | 示例 |
|---------|------|------|
| 事件 (Event) | 拥有专有标识的灾害现象 | `23·7海河特大洪水` |
| 地点 (Location) | 自然地理实体或行政区域 | `长江`、`湖北省武汉市` |
| 设施 (Facility) | 具有专有名称的人造结构 | `三峡大坝`、`京港澳高速` |

### 状态关系

| 关系类型 | 说明 | 示例 |
|---------|------|------|
| 导致 | 直接因果关系 | `持续暴雨` → `河流超警` |
| 间接导致 | 间接调制作用 | `硬质化地面` → `内涝加剧` |
| 触发 | 启动响应行动 | `水位超保证` → `应急响应` |

## 性能指标

- **精确率 (Precision)**: 提取结果的准确性
- **召回率 (Recall)**: 提取结果的完整性
- **F1 分数**: 综合评估指标

## 配置说明

### LLM 配置 (`config.json`)

完整的配置文件示例：

```json
{
  "llm": {
    "api_key": "sk-4b40a64ac5684b459a4ec3e1a393d48b",
    "base_url": "https://api.deepseek.com/v1",
    "model": "deepseek-reasoner",
    "temperature": 1,
    "max_tokens": 65536,
    "timeout": 60,
    "max_retries": 3,
    "retry_delay": 1.0,
    "stream": true,
    "force_json": false,
    "extra_body": {
      "enable_thinking": true
    }
  },
  "processing": {
    "chunk_size": 1000,
    "chunk_overlap": 200,
    "max_workers": 10,
    "enable_parallel": true
  }
}
```

#### 配置参数说明

**LLM 配置项**:
- `api_key`: DeepSeek API 密钥（必填）
- `base_url`: API 基础 URL
- `model`: 使用的模型名称（推荐 `deepseek-reasoner`）
- `temperature`: 生成温度（0-2，越高越随机）
- `max_tokens`: 最大生成 token 数
- `timeout`: 请求超时时间（秒）
- `max_retries`: 最大重试次数
- `retry_delay`: 重试延迟（秒）
- `stream`: 是否使用流式输出
- `force_json`: 是否强制 JSON 格式输出
- `extra_body.enable_thinking`: 启用推理链功能

**处理配置项**:
- `chunk_size`: 文档分块大小（字符数）
- `chunk_overlap`: 分块重叠大小（字符数）
- `max_workers`: 最大并行处理线程数
- `enable_parallel`: 是否启用并行处理

## 注意事项

1. **Neo4j 配置**: 
   - 必须安装 Neo4j 数据库（版本 4.x 或 5.x）
   - 必需插件：**APOC** 和 **Neo4j Spatial**
   - 需在 `neo4j.conf` 中配置启用 APOC 和 Spatial 过程
   - 执行流水线前确保 Neo4j 服务正在运行
2. **依赖库**: 需要手动克隆 `llmjson` 和 `json2graph-for-review` 两个仓库并使用 `pip install -e .` 安装
3. **首次使用**: 必须先复制 `config.example.json` 为 `config.json` 并配置您的 API 密钥
4. **API 额度**: API 密钥需要有足够的调用额度
5. **安全**: `config.json` 包含敏感信息，已在 `.gitignore` 中排除，请勿提交到版本控制
6. **目录**: `llmjson/` 和 `json2graph-for-review/` 目录已在 `.gitignore` 中排除

## 开发者

该项目用于洪涝灾害知识图谱的自动化构建，支持从文档到图数据库的完整流程。

## 许可证

请参考项目许可证文件。

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。
