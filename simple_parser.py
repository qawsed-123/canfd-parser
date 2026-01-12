#!/usr/bin/env python3
"""
简化的CANFD解析器使用方法
"""

import os
import sys
from canfd_parser import CANFDParser
from field_definitions import FIELD_DEFINITIONS, create_example_asc_file

def main():
    """简单示例使用"""
    
    # 检查是否有ASC文件
    if len(sys.argv) < 2:
        print("用法: python simple_parser.py <asc文件路径> [CAN ID]")
        print("示例: python simple_parser.py example_canfd.asc 100")
        print("\n如果没有ASC文件，可以运行以下命令创建示例文件:")
        print("python simple_parser.py --create-example")
        return
    
    if sys.argv[1] == "--create-example":
        create_example_asc_file()
        print("已创建示例ASC文件: example_canfd.asc")
        return
    
    file_path = sys.argv[1]
    can_id = int(sys.argv[2], 16) if len(sys.argv) > 2 else None
    
    # 创建解析器
    parser = CANFDParser()
    
    # 解析文件
    print(f"正在解析文件: {file_path}")
    messages = parser.parse_asc_file(file_path)
    
    if not messages:
        print("没有解析到有效报文")
        return
    
    # 显示统计信息
    parser.analyze_messages()
    
    # 如果没有指定CAN ID，显示可用ID
    if not can_id:
        print("\n检测到的CAN ID:")
        unique_ids = parser.df['can_id'].unique()
        for id_val in sorted(unique_ids):
            count = len(parser.df[parser.df['can_id'] == id_val])
            defined_fields = FIELD_DEFINITIONS.get(id_val, {})
            field_info = f" ({len(defined_fields)}个预定义字段)" if defined_fields else ""
            print(f"  {id_val:08X}: {count} 条报文{field_info}")
        
        print("\n预定义的CAN ID:")
        for id_val in sorted(FIELD_DEFINITIONS.keys()):
            if id_val in unique_ids:
                fields = FIELD_DEFINITIONS[id_val]
                print(f"  {id_val:08X}: {', '.join(fields.keys())}")
        return
    
    # 检查是否有预定义的字段
    if can_id in FIELD_DEFINITIONS:
        field_defs = FIELD_DEFINITIONS[can_id]
        print(f"\n使用预定义字段解析 CAN ID {can_id:08X}:")
        for field_name in field_defs.keys():
            print(f"  - {field_name}")
    else:
        print(f"\nCAN ID {can_id:08X} 没有预定义字段，将显示原始数据")
        field_defs = {
            '字节0': {'start_bit': 0, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
            '字节1': {'start_bit': 8, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
            '字节2': {'start_bit': 16, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
            '字节3': {'start_bit': 24, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
        }
    
    # 生成趋势图
    output_dir = "trend_plots"
    parser.plot_field_trends(can_id, field_defs, output_dir)
    parser.plot_all_fields_grid(can_id, field_defs, output_dir)
    
    print(f"\n分析完成！图表已保存到 {output_dir} 目录")

if __name__ == "__main__":
    main()
