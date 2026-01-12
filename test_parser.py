#!/usr/bin/env python3
"""
CANFD解析器测试脚本
"""

import os
import tempfile
from canfd_parser import CANFDParser
from field_definitions import create_example_asc_file

def test_basic_parsing():
    """测试基本解析功能"""
    print("=== 测试基本解析功能 ===")
    
    # 创建临时示例文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.asc', delete=False) as f:
        f.write("""0.000000000  CAN1  Rx   100    8   00 00 00 00 00 00 00 00
0.001000000  CAN1  Rx   100    8   10 00 20 00 50 00 00 00
0.002000000  CAN1  Rx   200    8   00 00 00 00 32 00 00 00
0.003000000  CAN1  Rx   200    8   64 00 7D 00 34 00 00 00
""")
        temp_file = f.name
    
    try:
        parser = CANFDParser()
        messages = parser.parse_asc_file(temp_file)
        
        print(f"解析到 {len(messages)} 条报文")
        assert len(messages) == 4, f"期望4条报文，实际{len(messages)}条"
        
        # 验证第一条报文
        first_msg = messages[0]
        assert first_msg['can_id'] == 0x100
        assert first_msg['dlc'] == 8
        assert len(first_msg['data_bytes']) == 8
        
        print("✅ 基本解析测试通过")
        
    finally:
        os.unlink(temp_file)

def test_field_extraction():
    """测试字段提取功能"""
    print("\n=== 测试字段提取功能 ===")
    
    parser = CANFDParser()
    
    # 测试数据：车速=256(0x0100), 转速=512(0x0200)
    test_data = [0x00, 0x01, 0x00, 0x02, 0x32, 0x00, 0x00, 0x00]
    
    field_defs = {
        '车速': {'start_bit': 0, 'length': 16, 'signed': False, 'scale': 0.1, 'offset': 0},
        '转速': {'start_bit': 16, 'length': 16, 'signed': False, 'scale': 0.25, 'offset': 0},
    }
    
    # 测试单个字段提取
    speed = parser._extract_field_value(test_data, 0, 16, False, 0.1, 0)
    rpm = parser._extract_field_value(test_data, 16, 16, False, 0.25, 0)
    
    assert abs(speed - 25.6) < 0.001, f"车速计算错误: {speed}"
    assert abs(rpm - 128.0) < 0.001, f"转速计算错误: {rpm}"
    
    print("✅ 字段提取测试通过")

def test_edge_cases():
    """测试边界情况"""
    print("\n=== 测试边界情况 ===")
    
    parser = CANFDParser()
    
    # 测试空数据
    result = parser._extract_field_value([], 0, 8, False, 1.0, 0)
    assert result == 0.0, "空数据处理错误"
    
    # 测试数据不足
    result = parser._extract_field_value([0x01], 8, 8, False, 1.0, 0)
    assert result == 0.0, "数据不足处理错误"
    
    # 测试有符号数
    result = parser._extract_field_value([0xFF], 0, 8, True, 1.0, 0)
    assert result == -1, "有符号数处理错误"
    
    print("✅ 边界情况测试通过")

def test_integration():
    """测试完整集成流程"""
    print("\n=== 测试完整集成流程 ===")
    
    # 创建示例文件
    create_example_asc_file("test_example.asc")
    
    try:
        parser = CANFDParser()
        messages = parser.parse_asc_file("test_example.asc")
        
        assert len(messages) > 0, "集成测试：没有解析到报文"
        
        # 测试字段提取
        field_defs = {
            '测试字段1': {'start_bit': 0, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
            '测试字段2': {'start_bit': 8, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': 0},
        }
        
        field_df = parser.extract_fields_by_id(0x100, field_defs)
        assert not field_df.empty, "集成测试：字段提取失败"
        
        print("✅ 集成测试通过")
        
    finally:
        if os.path.exists("test_example.asc"):
            os.unlink("test_example.asc")

def main():
    """运行所有测试"""
    print("开始CANFD解析器测试...")
    
    try:
        test_basic_parsing()
        test_field_extraction()
        test_edge_cases()
        test_integration()
        
        print("\n🎉 所有测试通过！")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()