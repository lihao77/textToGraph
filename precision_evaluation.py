#!/usr/bin/env python3
"""
精度评价代码：比较验证修改过的文件和grand_truth_validated1.json
基础实体和状态实体只比较ID，状态关系比较主客体ID
"""

import json
import sys
import os
import glob
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from typing import Dict, List, Set, Tuple, Any


def load_json_file(file_path: str) -> dict:
    """加载JSON文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 加载文件 {file_path} 失败: {e}")
        return {}


def extract_entity_ids(data: dict) -> Dict[str, Set[str]]:
    """提取数据中的所有ID"""
    ids = {
        'base_entities': set(),
        'state_entities': set(),
        'state_relations': set()
    }
    
    # 提取基础实体ID
    for entity in data.get('基础实体', []):
        entity_id = entity.get('唯一ID')
        if entity_id:
            ids['base_entities'].add(entity_id)
    
    # 提取状态实体ID
    for state in data.get('状态实体', []):
        state_id = state.get('状态ID')
        if state_id:
            ids['state_entities'].add(state_id)
    
    # 提取状态关系的完整关系对（主体ID+客体ID）
    for relation in data.get('状态关系', []):
        subject_id = relation.get('主体状态ID')
        object_id = relation.get('客体状态ID')
        if subject_id and object_id:
            # 创建关系对的唯一标识符
            relation_pair = f"{subject_id}->{object_id}"
            ids['state_relations'].add(relation_pair)
    
    return ids


def compare_ids(gold_ids: Set[str], pred_ids: Set[str], category_name: str) -> Dict[str, Any]:
    """比较两组ID，返回精度指标"""
    
    # 计算交集
    true_positives = gold_ids & pred_ids
    
    # 计算假阳性（预测有但实际没有）
    false_positives = pred_ids - gold_ids
    
    # 计算假阴性（实际有但预测没有）
    false_negatives = gold_ids - pred_ids
    
    # 计算指标
    precision = len(true_positives) / len(pred_ids) if len(pred_ids) > 0 else 0.0
    recall = len(true_positives) / len(gold_ids) if len(gold_ids) > 0 else 0.0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    
    # Jaccard相似度
    jaccard = len(true_positives) / len(gold_ids | pred_ids) if len(gold_ids | pred_ids) > 0 else 0.0
    
    return {
        'category': category_name,
        'gold_count': len(gold_ids),
        'pred_count': len(pred_ids),
        'true_positives': len(true_positives),
        'false_positives': len(false_positives),
        'false_negatives': len(false_negatives),
        'precision': precision,
        'recall': recall,
        'f1_score': f1_score,
        'jaccard_similarity': jaccard,
        'false_positive_list': list(false_positives),
        'false_negative_list': list(false_negatives)
    }


def compare_single_file(pred_file: str, gold_data: dict) -> Dict[str, Any]:
    """比较单个预测文件与黄金标准"""
    
    # 加载预测数据
    pred_data = load_json_file(pred_file)
    if not pred_data:
        return None
    
    # 提取ID
    gold_ids = extract_entity_ids(gold_data)
    pred_ids = extract_entity_ids(pred_data)
    
    # 比较各类ID
    comparisons = {}
    
    # 基础实体ID比较
    comparisons['base_entities'] = compare_ids(
        gold_ids['base_entities'], 
        pred_ids['base_entities'], 
        '基础实体'
    )
    
    # 状态实体ID比较
    comparisons['state_entities'] = compare_ids(
        gold_ids['state_entities'], 
        pred_ids['state_entities'], 
        '状态实体'
    )
    
    # 状态关系完整关系对比较
    comparisons['state_relations'] = compare_ids(
        gold_ids['state_relations'], 
        pred_ids['state_relations'], 
        '状态关系'
    )
    
    # 计算总体指标
    total_gold = sum(comp['gold_count'] for comp in comparisons.values())
    total_pred = sum(comp['pred_count'] for comp in comparisons.values())
    total_tp = sum(comp['true_positives'] for comp in comparisons.values())
    
    overall_precision = total_tp / total_pred if total_pred > 0 else 0.0
    overall_recall = total_tp / total_gold if total_gold > 0 else 0.0
    overall_f1 = 2 * (overall_precision * overall_recall) / (overall_precision + overall_recall) if (overall_precision + overall_recall) > 0 else 0.0
    
    return {
        'file_path': pred_file,
        'relative_path': os.path.relpath(pred_file, 'output2020'),
        'comparisons': comparisons,
        'overall_metrics': {
            'total_gold': total_gold,
            'total_pred': total_pred,
            'overall_precision': overall_precision,
            'overall_recall': overall_recall,
            'overall_f1_score': overall_f1
        }
    }


def create_precision_summary(comparison_results: List[Dict[str, Any]], output_dir: str) -> Dict[str, Any]:
    """创建精度评价汇总报告"""
    
    if not comparison_results:
        return None
    
    # 计算各类别的平均指标
    categories = ['base_entities', 'state_entities', 'state_relations']
    category_metrics = {}
    
    for category in categories:
        precisions = [result['comparisons'][category]['precision'] for result in comparison_results]
        recalls = [result['comparisons'][category]['recall'] for result in comparison_results]
        f1_scores = [result['comparisons'][category]['f1_score'] for result in comparison_results]
        
        category_metrics[category] = {
            'avg_precision': sum(precisions) / len(precisions),
            'avg_recall': sum(recalls) / len(recalls),
            'avg_f1_score': sum(f1_scores) / len(f1_scores),
            'max_precision': max(precisions),
            'min_precision': min(precisions),
            'max_recall': max(recalls),
            'min_recall': min(recalls),
            'max_f1_score': max(f1_scores),
            'min_f1_score': min(f1_scores)
        }
    
    # 计算总体平均指标
    overall_precisions = [result['overall_metrics']['overall_precision'] for result in comparison_results]
    overall_recalls = [result['overall_metrics']['overall_recall'] for result in comparison_results]
    overall_f1_scores = [result['overall_metrics']['overall_f1_score'] for result in comparison_results]
    
    summary = {
        'timestamp': datetime.now().isoformat(),
        'total_files_compared': len(comparison_results),
        'category_metrics': category_metrics,
        'overall_averages': {
            'avg_precision': sum(overall_precisions) / len(overall_precisions),
            'avg_recall': sum(overall_recalls) / len(overall_recalls),
            'avg_f1_score': sum(overall_f1_scores) / len(overall_f1_scores),
            'max_precision': max(overall_precisions),
            'min_precision': min(overall_precisions),
            'max_recall': max(overall_recalls),
            'min_recall': min(overall_recalls),
            'max_f1_score': max(overall_f1_scores),
            'min_f1_score': min(overall_f1_scores)
        },
        'file_results': comparison_results
    }
    
    # 保存汇总报告
    summary_path = os.path.join(output_dir, 'precision_evaluation_summary.json')
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 精度评价汇总报告已保存到: {summary_path}")
    
    return summary


def print_precision_summary(summary: Dict[str, Any]) -> None:
    """打印精度评价汇总"""
    print("\n" + "=" * 80)
    print("🎯 精度评价汇总报告")
    print("=" * 80)
    
    print(f"\n📊 总体统计:")
    print(f"   - 比较文件数量: {summary['total_files_compared']}")
    
    overall = summary['overall_averages']
    print(f"\n🎯 总体平均指标:")
    print(f"   - 平均精度: {overall['avg_precision']:.3f}")
    print(f"   - 平均召回率: {overall['avg_recall']:.3f}")
    print(f"   - 平均F1分数: {overall['avg_f1_score']:.3f}")
    print(f"   - 最高精度: {overall['max_precision']:.3f}")
    print(f"   - 最低精度: {overall['min_precision']:.3f}")
    print(f"   - 最高召回率: {overall['max_recall']:.3f}")
    print(f"   - 最低召回率: {overall['min_recall']:.3f}")
    
    print(f"\n📋 各类别详细指标:")
    print("-" * 80)
    
    category_names = {
        'base_entities': '基础实体',
        'state_entities': '状态实体',
        'state_relations': '状态关系'
    }
    
    for category, metrics in summary['category_metrics'].items():
        category_name = category_names.get(category, category)
        print(f"\n📂 {category_name}:")
        print(f"   平均精度: {metrics['avg_precision']:.3f} (最高: {metrics['max_precision']:.3f}, 最低: {metrics['min_precision']:.3f})")
        print(f"   平均召回率: {metrics['avg_recall']:.3f} (最高: {metrics['max_recall']:.3f}, 最低: {metrics['min_recall']:.3f})")
        print(f"   平均F1分数: {metrics['avg_f1_score']:.3f} (最高: {metrics['max_f1_score']:.3f}, 最低: {metrics['min_f1_score']:.3f})")
    
    print(f"\n📁 各文件详细结果:")
    print("-" * 80)
    
    # 按总体F1分数排序
    sorted_results = sorted(summary['file_results'], key=lambda x: x['overall_metrics']['overall_f1_score'], reverse=True)
    
    for i, result in enumerate(sorted_results, 1):
        overall = result['overall_metrics']
        relative_path = result['relative_path']
        
        # 根据F1分数显示不同表情符号
        if overall['overall_f1_score'] >= 0.9:
            emoji = "🌟"
        elif overall['overall_f1_score'] >= 0.8:
            emoji = "✅"
        elif overall['overall_f1_score'] >= 0.7:
            emoji = "⚠️"
        else:
            emoji = "❌"
        
        print(f"{i:2d}. {emoji} {relative_path}")
        print(f"     精度: {overall['overall_precision']:.3f} | "
              f"召回率: {overall['overall_recall']:.3f} | "
              f"F1分数: {overall['overall_f1_score']:.3f}")
    
    print("\n" + "=" * 80)


def batch_compare_with_gold_standard(gold_file: str = None,
                                 validated_dir: str = None):
    """批量比较验证文件与黄金标准"""

    # 获取当前脚本所在目录
    current_dir = Path(__file__).parent

    # 设置默认路径
    if gold_file is None:
        gold_file = str(current_dir / "data" / "groundTruth" / "GrandTruth copy.json")
    if validated_dir is None:
        validated_dir = str(current_dir / "validated_results")

    print("=" * 80)
    print("🚀 开始精度评价：比较验证文件与黄金标准")
    print("=" * 80)

    # 加载黄金标准数据
    print(f"📖 加载黄金标准: {gold_file}")
    gold_data = load_json_file(gold_file)
    if not gold_data:
        print("❌ 无法加载黄金标准数据")
        return
    
    print(f"✅ 黄金标准数据加载成功")
    print(f"   - 基础实体数量: {len(gold_data.get('基础实体', []))}")
    print(f"   - 状态实体数量: {len(gold_data.get('状态实体', []))}")
    print(f"   - 状态关系数量: {len(gold_data.get('状态关系', []))}")
    
    # 查找所有验证后的文件
    pattern = os.path.join(validated_dir, "**", "*data.json")
    validated_files = glob.glob(pattern, recursive=True)
    
    if not validated_files:
        print(f"❌ 在目录 {validated_dir} 中未找到任何 *data.json 文件")
        return
    
    print(f"\n📋 找到 {len(validated_files)} 个待比较文件:")
    for i, file_path in enumerate(validated_files, 1):
        relative_path = os.path.relpath(file_path, validated_dir)
        print(f"   {i:2d}. {relative_path}")
    
    # 比较所有文件
    comparison_results = []
    for i, file_path in enumerate(validated_files, 1):
        print(f"\n🔄 进度: {i}/{len(validated_files)}")
        result = compare_single_file(file_path, gold_data)
        if result:
            comparison_results.append(result)
            print(f"✅ 完成比较: {os.path.relpath(file_path, validated_dir)}")
    
    # 创建精度评价汇总
    output_dir = os.path.dirname(gold_file) if os.path.dirname(gold_file) else '.'
    summary = create_precision_summary(comparison_results, output_dir)
    
    # 打印汇总报告
    if summary:
        print_precision_summary(summary)
    
    print(f"\n🎉 精度评价完成！")
    print(f"📊 汇总报告保存在: {os.path.join(output_dir, 'precision_evaluation_summary.json')}")


def main():
    """主函数"""
    try:
        # 执行批量比较
        batch_compare_with_gold_standard()
        
    except Exception as e:
        print(f"\n❌ 精度评价过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()