#!/usr/bin/env python3
"""
独立的Java Controller分析工具

使用方法:
python cli.py <repo_path> [options]

示例:
python cli.py /path/to/java/project --output result
python cli.py /path/to/java/project --output result --print
"""

import argparse
import sys
import os
from standalone_parser import StandaloneJavaParser


def main():
    parser = argparse.ArgumentParser(
        description='独立的Java Controller分析工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s /path/to/java/project
  %(prog)s /path/to/java/project --output result
  %(prog)s /path/to/java/project --output result --print
        """
    )
    
    parser.add_argument(
        'repo_path',
        help='Java项目仓库的路径'
    )
    
    parser.add_argument(
        '--output', '-o',
        default='controller_analysis',
        help='输出文件名（不包含扩展名，默认: controller_analysis）'
    )
    
    parser.add_argument(
        '--print', '-p',
        action='store_true',
        help='同时在控制台打印结果'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='详细输出模式'
    )
    
    args = parser.parse_args()
    
    # 验证输入路径
    if not os.path.exists(args.repo_path):
        print(f"错误: 路径不存在: {args.repo_path}")
        sys.exit(1)
    
    if not os.path.isdir(args.repo_path):
        print(f"错误: 指定路径不是目录: {args.repo_path}")
        sys.exit(1)
    
    try:
        print(f"开始分析Java项目: {args.repo_path}")
        print("=" * 50)
        
        # 创建解析器并执行分析
        parser_instance = StandaloneJavaParser(args.repo_path)
        controllers = parser_instance.parse()
        
        print("=" * 50)
        print(f"分析完成！")
        print(f"处理文件数: {parser_instance._code_file_count}")
        print(f"发现Controller数: {len(controllers)}")
        
        if controllers:
            print("\n发现的Controller:")
            for controller in controllers:
                api_count = len(controller.apis)
                print(f"  - {controller.class_name}: {api_count} 个API")
        
        # 保存到文件
        parser_instance.save_to_file(args.output)
        
        # 如果需要打印到控制台
        if args.print:
            print("\n" + "=" * 50)
            print("分析结果:")
            print("=" * 50)
            print(parser_instance.to_json())
        
        print(f"\n分析完成! 结果已保存.")
        
    except Exception as e:
        print(f"分析过程中出现错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()