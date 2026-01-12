# CANFD报文解析器

一个用于解析标准ASC格式CANFD日志文件并生成字段趋势图的Python工具。

## 功能特性

- ✅ 解析标准ASC格式CANFD日志文件
- ✅ 提取CANFD报文中的各个字段
- ✅ 自动生成每个字段的时间趋势图
- ✅ 支持自定义字段解析规则
- ✅ 网格视图显示多个字段
- ✅ 统计分析功能

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 1. 创建示例文件（测试用）

```bash
python simple_parser.py --create-example
```

### 2. 基本使用

```bash
# 查看文件中的CAN ID
python simple_parser.py your_canfd_file.asc

# 解析特定CAN ID并生成趋势图
python simple_parser.py your_canfd_file.asc 100
```

### 3. 高级使用

```bash
# 使用完整的解析器
python canfd_parser.py your_canfd_file.asc --can-id 100 --output my_plots
```

## ASC文件格式说明

解析器支持标准ASC格式的CANFD日志：

```
timestamp channel direction ID DLC data0 data1 ... flags
```

示例：
```
0.000000000  CAN1  Rx   100    8   00 00 00 00 00 00 00 00
0.001000000  CAN1  Rx   100    8   10 00 20 00 50 00 00 00
```

## 字段定义配置

在 `field_definitions.py` 中配置CAN ID的字段解析规则：

```python
FIELD_DEFINITIONS = {
    0x100: {
        '车速': {'start_bit': 0, 'length': 16, 'signed': False, 'scale': 0.1, 'offset': 0},
        '转速': {'start_bit': 16, 'length': 16, 'signed': False, 'scale': 0.25, 'offset': 0},
    },
}
```

参数说明：
- `start_bit`: 字段起始位（0-based）
- `length`: 字段长度（位）
- `signed`: 是否为有符号数
- `scale`: 缩放因子
- `offset`: 偏移量

## 输出文件

解析器会生成以下文件：

- 单个字段趋势图：`plots/CAN_XXXXXXXX_字段名_trend.png`
- 字段网格图：`plots/CAN_XXXXXXXX_all_fields_grid.png`

## API使用示例

```python
from canfd_parser import CANFDParser
from field_definitions import FIELD_DEFINITIONS

# 创建解析器
parser = CANFDParser()

# 解析文件
messages = parser.parse_asc_file("canfd_log.asc")

# 分析数据
parser.analyze_messages()

# 提取特定CAN ID的字段
field_df = parser.extract_fields_by_id(0x100, FIELD_DEFINITIONS[0x100])

# 生成趋势图
parser.plot_field_trends(0x100, FIELD_DEFINITIONS[0x100], "output_plots")
```

## 支持的功能

### 解析功能
- 标准ASC格式支持
- CAN FD扩展帧支持
- 多通道支持
- 时间戳解析
- 标志位解析

### 分析功能
- 报文统计
- CAN ID频率分析
- 时间范围分析
- 通道使用情况

### 可视化功能
- 单个字段趋势图
- 多字段网格图
- 时间轴格式化
- 高分辨率图片输出

## 常见问题

### Q: 如何自定义字段解析规则？
A: 编辑 `field_definitions.py` 文件中的 `FIELD_DEFINITIONS` 字典。

### Q: 支持的CAN FD数据长度？
A: 支持标准CAN FD，最多64字节数据。

### Q: 如何处理不同的时间戳格式？
A: 目前支持Unix时间戳格式，如需其他格式可修改 `_parse_asc_line` 方法。

## 文件结构

```
canfd_parser/
├── canfd_parser.py     # 主解析器
├── simple_parser.py    # 简化版使用示例
├── field_definitions.py # 字段定义配置
├── requirements.txt    # 依赖包
└── README.md          # 说明文档
```

## 贡献

欢迎提交Issue和Pull Request来改进这个工具。