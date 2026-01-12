"""
CANFD报文字段定义配置
用于配置不同CAN ID的字段解析规则
"""

# 示例字段定义配置
# 格式：CAN_ID: {'字段名': {'start_bit': 起始位, 'length': 长度, 'signed': 是否有符号, 'scale': 缩放因子, 'offset': 偏移量}}

FIELD_DEFINITIONS = {
    # 示例：车速报文 (CAN ID 0x100)
    0x100: {
        '车速': {'start_bit': 0, 'length': 16, 'signed': False, 'scale': 0.1, 'offset': 0},
        '转速': {'start_bit': 16, 'length': 16, 'signed': False, 'scale': 0.25, 'offset': 0},
        '水温': {'start_bit': 32, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': -40},
        '油压': {'start_bit': 40, 'length': 8, 'signed': False, 'scale': 0.1, 'offset': 0},
    },
    
    # 示例：电池信息 (CAN ID 0x200)
    0x200: {
        '电池电压': {'start_bit': 0, 'length': 16, 'signed': False, 'scale': 0.01, 'offset': 0},
        '电池电流': {'start_bit': 16, 'length': 16, 'signed': True, 'scale': 0.1, 'offset': 0},
        'SOC': {'start_bit': 32, 'length': 8, 'signed': False, 'scale': 0.5, 'offset': 0},
        '温度': {'start_bit': 40, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': -40},
    },
    
    # 示例：车辆状态 (CAN ID 0x300)
    0x300: {
        '档位': {'start_bit': 0, 'length': 4, 'signed': False, 'scale': 1.0, 'offset': 0},
        '刹车状态': {'start_bit': 4, 'length': 1, 'signed': False, 'scale': 1.0, 'offset': 0},
        '转向灯': {'start_bit': 5, 'length': 2, 'signed': False, 'scale': 1.0, 'offset': 0},
        '车门状态': {'start_bit': 8, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
    },
}

# 常见的CANFD DLC对应关系
DLC_TO_BYTES = {
    0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8,
    9: 12, 10: 16, 11: 20, 12: 24, 13: 32, 14: 48, 15: 64
}

def get_field_definition(can_id):
    """获取指定CAN ID的字段定义"""
    return FIELD_DEFINITIONS.get(can_id, {})

def list_defined_ids():
    """列出所有已定义的CAN ID"""
    return list(FIELD_DEFINITIONS.keys())

def add_field_definition(can_id, field_name, start_bit, length, signed=False, scale=1.0, offset=0.0):
    """添加新的字段定义"""
    if can_id not in FIELD_DEFINITIONS:
        FIELD_DEFINITIONS[can_id] = {}
    
    FIELD_DEFINITIONS[can_id][field_name] = {
        'start_bit': start_bit,
        'length': length,
        'signed': signed,
        'scale': scale,
        'offset': offset
    }

# 测试用示例ASC数据
EXAMPLE_ASC_DATA = """
// CAN FD Logger - Vector CANoe
// 时间戳      通道  方向 CAN ID DLC 数据字节                       标志位
0.000000000  CAN1  Rx   100    8   00 00 00 00 00 00 00 00        
0.001000000  CAN1  Rx   100    8   10 00 20 00 50 00 00 00        
0.002000000  CAN1  Rx   100    8   20 00 40 00 55 00 00 00        
0.003000000  CAN1  Rx   100    8   30 00 60 00 60 00 00 00        
0.004000000  CAN1  Rx   200    8   00 00 00 00 32 00 00 00        
0.005000000  CAN1  Rx   200    8   64 00 7D 00 34 00 00 00        
"""

def create_example_asc_file(filename="example_canfd.asc"):
    """创建示例ASC文件用于测试"""
    with open(filename, 'w') as f:
        f.write(EXAMPLE_ASC_DATA)
    print(f"已创建示例文件: {filename}")