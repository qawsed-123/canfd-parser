#!/usr/bin/env python3
"""
CANFD报文解析器
功能：解析标准ASC格式的CANFD日志文件，提取字段并生成趋势图
"""

import re
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
import struct
import argparse
import os

class CANFDParser:
    """CANFD报文解析器"""
    
    def __init__(self):
        self.messages = []
        self.df = None
        
    def parse_asc_file(self, file_path: str) -> List[Dict]:
        """
        解析ASC格式的CANFD日志文件
        
        ASC格式示例：
        timestamp channel direction ID DLC data0 data1 ... flags
        """
        messages = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('//'):
                        continue
                        
                    message = self._parse_asc_line(line, line_num)
                    if message:
                        messages.append(message)
                        
        except FileNotFoundError:
            print(f"错误：文件 {file_path} 不存在")
            return []
        except Exception as e:
            print(f"解析文件时出错：{e}")
            return []
            
        self.messages = messages
        self._create_dataframe()
        return messages
    
    def _parse_asc_line(self, line: str, line_num: int) -> Optional[Dict]:
        """解析单行ASC格式数据"""
        try:
            # 移除注释部分
            if '//' in line:
                line = line.split('//')[0].strip()
            
            # 分割字段
            parts = line.split()
            if len(parts) < 4:
                return None
                
            # 解析时间戳和基本信息
            timestamp = float(parts[0])
            channel = parts[1]
            direction = parts[2]
            can_id = int(parts[3], 16)  # 16进制ID
            
            # 解析CANFD特定字段
            dlc = int(parts[4])  # 数据长度代码
            data_start = 5
            
            # 解析数据字节
            data_bytes = []
            for i in range(data_start, min(data_start + 64, len(parts))):  # CANFD最多64字节
                try:
                    byte_val = int(parts[i], 16)
                    data_bytes.append(byte_val)
                except ValueError:
                    break
            
            # 解析标志位（如果有）
            flags = {}
            for part in parts[data_start + len(data_bytes):]:
                if '=' in part:
                    key, value = part.split('=')
                    flags[key] = value
            
            message = {
                'timestamp': timestamp,
                'datetime': datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(seconds=timestamp),
                'channel': channel,
                'direction': direction,
                'can_id': can_id,
                'dlc': dlc,
                'data_bytes': data_bytes,
                'data_hex': ' '.join([f'{b:02X}' for b in data_bytes]),
                'flags': flags,
                'line_number': line_num
            }
            
            return message
            
        except Exception as e:
            print(f"解析第 {line_num} 行时出错：{e}")
            print(f"问题行：{line}")
            return None
    
    def _create_dataframe(self):
        """创建DataFrame用于数据分析"""
        if not self.messages:
            return
            
        self.df = pd.DataFrame(self.messages)
        
    def analyze_messages(self):
        """分析报文统计数据"""
        if self.df is None:
            print("没有数据可分析")
            return
            
        print("=== CANFD报文分析报告 ===")
        print(f"总报文数量: {len(self.df)}")
        print(f"时间范围: {self.df['datetime'].min()} 到 {self.df['datetime'].max()}")
        print(f"CAN ID数量: {self.df['can_id'].nunique()}")
        print(f"通道数量: {self.df['channel'].nunique()}")
        
        # 按CAN ID统计
        id_stats = self.df['can_id'].value_counts()
        print("\nCAN ID统计:")
        for can_id, count in id_stats.head(10).items():
            print(f"  {can_id:08X}: {count} 条报文")
    
    def extract_fields_by_id(self, can_id: int, field_definitions: Dict) -> pd.DataFrame:
        """
        根据CAN ID提取特定字段
        field_definitions: {'字段名': {'start_bit': 开始位, 'length': 长度, 'signed': 是否有符号, 'scale': 缩放因子}}
        """
        if self.df is None:
            print("没有数据可分析")
            return pd.DataFrame()
            
        # 筛选指定CAN ID的报文
        filtered_df = self.df[self.df['can_id'] == can_id].copy()
        
        # 提取字段
        for field_name, definition in field_definitions.items():
            start_bit = definition.get('start_bit', 0)
            length = definition.get('length', 1)
            signed = definition.get('signed', False)
            scale = definition.get('scale', 1.0)
            offset = definition.get('offset', 0.0)
            
            filtered_df[field_name] = filtered_df['data_bytes'].apply(
                lambda x: self._extract_field_value(x, start_bit, length, signed, scale, offset)
            )
        
        return filtered_df
    
    def _extract_field_value(self, data_bytes: List[int], start_bit: int, length: int, 
                           signed: bool, scale: float, offset: float) -> float:
        """从数据字节中提取字段值"""
        if not data_bytes:
            return 0.0
            
        # 计算起始字节和位偏移
        start_byte = start_bit // 8
        bit_offset = start_bit % 8
        
        # 确保数据长度足够
        bytes_needed = (bit_offset + length + 7) // 8
        if start_byte + bytes_needed > len(data_bytes):
            return 0.0
        
        # 提取相关字节
        relevant_bytes = data_bytes[start_byte:start_byte + bytes_needed]
        
        # 转换为整数
        value = 0
        for i, byte_val in enumerate(relevant_bytes):
            value |= byte_val << (i * 8)
        
        # 应用位掩码
        bit_mask = (1 << length) - 1
        value = (value >> bit_offset) & bit_mask
        
        # 处理有符号数
        if signed and value & (1 << (length - 1)):
            value = value - (1 << length)
        
        # 应用缩放和偏移
        return value * scale + offset
    
    def plot_field_trends(self, can_id: int, field_definitions: Dict, 
                         output_dir: str = "plots", figsize=(12, 8)):
        """为指定CAN ID的所有字段生成趋势图"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 提取字段数据
        field_df = self.extract_fields_by_id(can_id, field_definitions)
        if field_df.empty:
            print(f"没有找到CAN ID {can_id:08X} 的数据")
            return
        
        # 为每个字段生成趋势图
        for field_name in field_definitions.keys():
            if field_name not in field_df.columns:
                continue
                
            plt.figure(figsize=figsize)
            plt.plot(field_df['datetime'], field_df[field_name], 
                    linewidth=1, alpha=0.7)
            
            plt.title(f'CAN ID {can_id:08X} - {field_name} 趋势图')
            plt.xlabel('时间')
            plt.ylabel(field_name)
            plt.grid(True, alpha=0.3)
            
            # 格式化时间轴
            plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
            plt.gca().xaxis.set_major_locator(mdates.MinuteLocator(interval=1))
            plt.xticks(rotation=45)
            
            plt.tight_layout()
            
            # 保存图片
            filename = f"CAN_{can_id:08X}_{field_name.replace(' ', '_')}_trend.png"
            filepath = os.path.join(output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"已生成趋势图: {filepath}")
    
    def plot_all_fields_grid(self, can_id: int, field_definitions: Dict, 
                           output_dir: str = "plots", figsize=(15, 10)):
        """生成所有字段的网格图"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        field_df = self.extract_fields_by_id(can_id, field_definitions)
        if field_df.empty:
            print(f"没有找到CAN ID {can_id:08X} 的数据")
            return
        
        n_fields = len(field_definitions)
        if n_fields == 0:
            return
        
        # 计算网格布局
        cols = min(3, n_fields)
        rows = (n_fields + cols - 1) // cols
        
        fig, axes = plt.subplots(rows, cols, figsize=figsize)
        if n_fields == 1:
            axes = [axes]
        else:
            axes = axes.flatten()
        
        for i, (field_name, definition) in enumerate(field_definitions.items()):
            if i >= len(axes):
                break
                
            ax = axes[i]
            ax.plot(field_df['datetime'], field_df[field_name], 
                   linewidth=1, alpha=0.7)
            
            ax.set_title(f'{field_name}')
            ax.set_xlabel('时间')
            ax.set_ylabel(field_name)
            ax.grid(True, alpha=0.3)
            
            # 格式化时间轴
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
            ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=1))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        # 隐藏多余的子图
        for i in range(n_fields, len(axes)):
            axes[i].set_visible(False)
        
        plt.suptitle(f'CAN ID {can_id:08X} - 所有字段趋势图', fontsize=16)
        plt.tight_layout()
        
        # 保存图片
        filename = f"CAN_{can_id:08X}_all_fields_grid.png"
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"已生成网格趋势图: {filepath}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='CANFD报文解析器')
    parser.add_argument('file', help='ASC格式的CANFD日志文件')
    parser.add_argument('--can-id', type=lambda x: int(x, 16), help='要分析的CAN ID（16进制）')
    parser.add_argument('--output', default='plots', help='输出目录')
    
    args = parser.parse_args()
    
    # 创建解析器
    parser_obj = CANFDParser()
    
    # 解析文件
    print(f"正在解析文件: {args.file}")
    messages = parser_obj.parse_asc_file(args.file)
    
    if not messages:
        print("没有解析到有效报文")
        return
    
    # 分析数据
    parser_obj.analyze_messages()
    
    # 如果没有指定CAN ID，显示可用ID列表
    if not args.can_id:
        print("\n可用的CAN ID:")
        unique_ids = parser_obj.df['can_id'].unique()
        for can_id in sorted(unique_ids):
            count = len(parser_obj.df[parser_obj.df['can_id'] == can_id])
            print(f"  {can_id:08X} ({count} 条报文)")
        return
    
    # 示例字段定义（需要根据实际情况修改）
    field_definitions = {
        '车速': {'start_bit': 0, 'length': 16, 'signed': False, 'scale': 0.1, 'offset': 0},
        '转速': {'start_bit': 16, 'length': 16, 'signed': False, 'scale': 0.25, 'offset': 0},
        '水温': {'start_bit': 32, 'length': 8, 'signed': False, 'scale': 1.0, 'offset': -40},
        '油压': {'start_bit': 40, 'length': 8, 'signed': False, 'scale': 0.1, 'offset': 0},
    }
    
    # 生成趋势图
    print(f"\n为CAN ID {args.can_id:08X} 生成趋势图...")
    parser_obj.plot_field_trends(args.can_id, field_definitions, args.output)
    parser_obj.plot_all_fields_grid(args.can_id, field_definitions, args.output)
    
    print(f"\n分析完成！图表已保存到 {args.output} 目录")


if __name__ == "__main__":
    main()