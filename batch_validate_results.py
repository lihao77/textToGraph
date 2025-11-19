#!/usr/bin/env python3
"""
批量验证output2020目录下所有以_result.json结尾的文件
"""

import json
import sys
import os
import glob
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目路径到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'json_generator'))

from llmjson.validator import DataValidator_1 as DataValidator


def load_json_file(file_path: str) -> dict:
    """加载JSON文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 加载文件 {file_path} 失败: {e}")
        return {}


def save_json_file(file_path: str, data: dict, indent: int = 2) -> None:
    """保存JSON文件"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
    except Exception as e:
        print(f"❌ 保存文件 {file_path} 失败: {e}")


def validate_single_file(file_path: str, validator: DataValidator) -> dict:
    """验证单个文件"""
    print(f"\n📁 正在验证: {file_path}")
    
    # 加载数据
    data = load_json_file(file_path)
    if not data:
        print(f"❌ 无法加载数据，跳过该文件")
        return None
    
    # 执行验证
    validated_data, validation_report = validator.validate_data(data)
    
    # 获取摘要
    summary = validator.get_validation_summary()
    
    # 返回验证结果
    return {
        'file_path': file_path,
        'data': data,
        'validated_data': validated_data,
        'validation_report': validation_report,
        'summary': summary
    }


def create_summary_report(validation_results: list, input_dir: str) -> dict:
    """创建汇总报告"""
    print("\n📊 创建汇总报告...")
    
    total_files = len(validation_results)
    total_errors = 0
    total_warnings = 0
    total_corrections = 0
    total_items = 0
    
    file_results = []
    
    for result in validation_results:
        if result is None:
            continue
            
        summary = result['summary']
        file_path = result['file_path']
        # 显示相对于输入目录的路径，更有意义
        try:
            relative_path = os.path.relpath(file_path, input_dir)
            # 如果相对路径太长，可以显示父目录名称
            if len(relative_path) > 100:
                # 获取倒数第二级目录作为标识
                path_parts = relative_path.split(os.sep)
                if len(path_parts) >= 2:
                    relative_path = f"{path_parts[-2]}/{path_parts[-1]}"
        except ValueError:
            # 如果无法计算相对路径，使用文件所在目录名
            relative_path = f"{os.path.basename(os.path.dirname(file_path))}/{os.path.basename(file_path)}"
        
        file_total = summary['total_items_processed']
        file_errors = summary['error_count']
        file_warnings = summary['warning_count']
        file_corrections = summary['correction_count']
        file_error_rate = summary['error_rate']
        
        total_items += file_total
        total_errors += file_errors
        total_warnings += file_warnings
        total_corrections += file_corrections
        
        file_result = {
            'file_name': relative_path,
            'full_path': file_path,  # 保留完整路径用于调试
            'total_items': file_total,
            'errors': file_errors,
            'warnings': file_warnings,
            'corrections': file_corrections,
            'error_rate': file_error_rate,
            'success_rate': 1.0 - file_error_rate
        }
        file_results.append(file_result)
    
    # 计算总体统计
    overall_error_rate = total_errors / total_items if total_items > 0 else 0.0
    overall_success_rate = 1.0 - overall_error_rate
    
    # 创建汇总报告数据
    summary_report = {
        'timestamp': datetime.now().isoformat(),
        'overall_statistics': {
            'total_files': total_files,
            'total_items_processed': total_items,
            'total_errors': total_errors,
            'total_warnings': total_warnings,
            'total_corrections': total_corrections,
            'overall_error_rate': overall_error_rate,
            'overall_success_rate': overall_success_rate,
            'average_errors_per_file': total_errors / total_files if total_files > 0 else 0,
            'average_warning_rate': total_warnings / total_files if total_files > 0 else 0
        },
        'file_results': file_results
    }
    
    return summary_report


def print_summary_report(summary_report: dict) -> None:
    """打印汇总报告"""
    overall_stats = summary_report['overall_statistics']
    
    print("\n" + "=" * 80)
    print("🎯 批量验证汇总报告")
    print("=" * 80)
    
    print(f"\n📊 总体统计:")
    print(f"   - 验证文件数量: {overall_stats['total_files']}")
    print(f"   - 总处理项目数: {overall_stats['total_items_processed']}")
    print(f"   - 总错误数量: {overall_stats['total_errors']}")
    print(f"   - 总警告数量: {overall_stats['total_warnings']}")
    print(f"   - 总修正数量: {overall_stats['total_corrections']}")
    print(f"   - 总体错误率: {overall_stats['overall_error_rate']:.2%}")
    print(f"   - 总体成功率: {overall_stats['overall_success_rate']:.2%}")
    print(f"   - 平均每文件错误数: {overall_stats['average_errors_per_file']:.1f}")
    
    print(f"\n📋 各文件详细结果:")
    print("-" * 80)
    
    # 按错误率排序，最差的文件在前
    sorted_results = sorted(summary_report['file_results'], key=lambda x: x['error_rate'], reverse=True)
    
    for i, file_result in enumerate(sorted_results, 1):
        status_emoji = "❌" if file_result['error_rate'] > 0.5 else "⚠️" if file_result['error_rate'] > 0.1 else "✅"
        
        print(f"{i:2d}. {status_emoji} {file_result['file_name']}")
        print(f"     项目数: {file_result['total_items']:4d} | "
              f"错误: {file_result['errors']:3d} | "
              f"警告: {file_result['warnings']:3d} | "
              f"修正: {file_result['corrections']:3d} | "
              f"错误率: {file_result['error_rate']:6.1%} | "
              f"成功率: {file_result['success_rate']:6.1%}")
    
    print("\n" + "=" * 80)


def batch_validate_result_files(output_dir: str = None, validated_output_dir: str = None, save_validated: bool = True):
    """批量验证所有以_result.json结尾的文件

    Args:
        output_dir: 输入目录，包含要验证的文件，如果为None则使用当前目录下的output文件夹
        validated_output_dir: 自定义输出目录，如果为None则使用默认目录
        save_validated: 是否保存验证后的文件
    """
    
    # 如果output_dir为None，使用当前目录下的output文件夹
    if output_dir is None:
        output_dir = os.path.join(os.getcwd(), "output")

    print("=" * 80)
    print(f"🚀 开始批量验证 {output_dir} 目录下的所有 merged_data.json 文件")
    print("=" * 80)

    # 查找所有以merged_data.json结尾的文件，但排除validated_results目录
    pattern = os.path.join(output_dir, "**", "merged_data.json")
    print(f"\n🔍 正在查找文件，使用模式: {pattern}")
    all_files = glob.glob(pattern, recursive=True)
    
    # 过滤掉validated_results目录中的文件
    result_files = []
    for file_path in all_files:
        # 检查文件路径中是否包含validated_results
        if "validated_results" not in file_path:
            result_files.append(file_path)
    
    print(f"📋 过滤后找到 {len(result_files)} 个原始文件 (排除了 {len(all_files) - len(result_files)} 个验证结果文件):")
    print(f"📋 过滤后找到 {len(result_files)} 个原始文件 (排除了 {len(all_files) - len(result_files)} 个验证结果文件):")
    
    if not result_files:
        print("❌ 未找到任何原始的 merged_data.json 文件")
        return
    
    for i, file_path in enumerate(result_files, 1):
        relative_path = os.path.relpath(file_path, output_dir)
        print(f"   {i:2d}. {relative_path}")
    
    # 创建验证器
    print(f"\n🔧 创建数据验证器...")
    validator = DataValidator()
    
    # 确定输出目录
    if validated_output_dir is None:
        # 使用当前运行路径作为输出目录
        validated_dir = os.path.join(os.getcwd(), "validated_results")
    else:
        validated_dir = validated_output_dir
        
    os.makedirs(validated_dir, exist_ok=True)
    
    print(f"📂 验证后的文件将保存到: {validated_dir}")
    
    # 验证所有文件
    validation_results = []
    for i, file_path in enumerate(result_files, 1):
        print(f"\n🔄 进度: {i}/{len(result_files)}")
        result = validate_single_file(file_path, validator)
        validation_results.append(result)
        
        # 如果验证成功且需要保存验证后的文件
        if result and save_validated:
            # 创建对应的输出文件路径
            relative_path = os.path.relpath(file_path, output_dir)
            validated_path = os.path.join(validated_dir, relative_path)
            
            # 确保目录存在
            os.makedirs(os.path.dirname(validated_path), exist_ok=True)
            
            # 保存验证后的数据
            save_json_file(validated_path, result['validated_data'])
            
            # 保存验证报告
            report_path = validated_path.replace('merged_data.json', 'validation_report.json')
            save_json_file(report_path, result['validation_report'])
            
            print(f"✅ 验证后的数据已保存到: {validated_path}")
            print(f"✅ 验证报告已保存到: {report_path}")
    
    # 创建汇总报告（保存到验证输出目录）
    summary_report = create_summary_report(validation_results, output_dir)
    
    # 保存汇总报告
    summary_report_path = os.path.join(validated_dir, 'batch_validation_summary.json')
    save_json_file(summary_report_path, summary_report)
    print(f"✅ 汇总报告已保存到: {summary_report_path}")
    
    # 打印汇总报告
    print_summary_report(summary_report)
    
    print(f"\n🎉 批量验证完成！")
    print(f"📁 验证后的文件保存在: {validated_dir}")
    print(f"📊 汇总报告保存在: {os.path.join(validated_dir, 'batch_validation_summary.json')}")


def main():
    """主函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description='批量验证JSON文件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python batch_validate_results.py                                    # 使用默认设置
  python batch_validate_results.py -i output                          # 指定输入目录
  python batch_validate_results.py -o c:\\custom\\output              # 指定输出目录
  python batch_validate_results.py -i data -o results --no-save       # 完整自定义
注意：默认输出目录为当前运行目录下的validated_results文件夹
        """
    )
    
    parser.add_argument(
        '-i', '--input-dir',
        type=str,
        default=None,
        help='输入目录，包含要验证的merged_data.json文件 (默认: 当前目录下的output文件夹)'
    )
    
    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default=None,
        help='输出目录，验证后的文件保存位置 (默认: 当前目录下的validated_results)'
    )
    
    parser.add_argument(
        '--no-save',
        action='store_true',
        help='不保存验证后的文件，只显示验证报告'
    )
    
    args = parser.parse_args()
    
    try:
        print(f"📋 配置信息:")
        print(f"   - 输入目录: {args.input_dir}")
        print(f"   - 输出目录: {args.output_dir or os.path.join(os.getcwd(), 'validated_results')}")
        print(f"   - 保存文件: {'否' if args.no_save else '是'}")
        
        # 执行批量验证
        batch_validate_result_files(
            output_dir=args.input_dir,
            validated_output_dir=args.output_dir,
            save_validated=not args.no_save
        )
        
    except Exception as e:
        print(f"\n❌ 批量验证过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()