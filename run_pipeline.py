#!/usr/bin/env python3
"""
灾害知识图谱处理管道
按顺序执行四个步骤：
1. get_json.py - 从文档提取JSON数据
2. batch_validate_results.py - 验证输出文件结构
3. precision_evaluation.py - 与groundTruth对比评估精度
4. spatial_data_storage.py - 将验证完的数据存入Neo4j数据库并构建空间图谱
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

# 配置日志
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PipelineRunner:
    def __init__(self, base_dir: Path = None):
        self.base_dir = base_dir or Path(__file__).parent
        self.output_dir = None
        self.validated_dir = None
        self.precision_result = None
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        

    def run_step1_get_json(self):
        """步骤1：运行get_json.py提取数据"""
        logger.info("=" * 60)
        logger.info("步骤1：开始运行get_json.py提取JSON数据")
        logger.info("=" * 60)
        
        try:
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'  # 再次确保
            # 运行get_json.py
            result = subprocess.run(
                [sys.executable, str(self.base_dir / "get_json.py")],
                capture_output=True,
                text=True,
                encoding='utf-8',
                env=env,
                cwd=str(self.base_dir)
            )

            if result.returncode != 0:
                logger.error(f"get_json.py执行失败: {result.stderr}")
                return False

            # 解析输出获取输出目录
            output_lines = result.stdout.strip().split('\n')
            for line in output_lines:
                if '📁 输出目录:' in line:
                    self.output_dir = line.split('📁 输出目录:')[1].strip()
                    break

            if not self.output_dir:
                # 如果没有找到输出目录，使用默认路径
                self.output_dir = str(self.base_dir / "output")

            logger.info(f"✅ 步骤1完成，输出目录: {self.output_dir}")
            logger.info("输出信息:")
            logger.info(result.stdout)
            return True

        except Exception as e:
            logger.error(f"步骤1执行异常: {e}")
            return False

    def run_step2_validate(self):
        """步骤2：运行batch_validate_results.py验证数据"""
        logger.info("=" * 60)
        logger.info("步骤2：开始运行batch_validate_results.py验证数据")
        logger.info("=" * 60)

        try:
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'  # 再次确保
            # 构建命令
            cmd = [
                sys.executable,
                str(self.base_dir / "batch_validate_results.py"),
                "-i", self.output_dir
            ]

            logger.info(f"执行命令: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                env=env,
                cwd=str(self.base_dir)
            )

            if result.returncode != 0:
                logger.error(f"batch_validate_results.py执行失败: {result.stderr}")
                return False

            # 验证结果目录
            self.validated_dir = str(self.base_dir / "validated_results")

            logger.info("✅ 步骤2完成")
            logger.info("输出信息:")
            logger.info(result.stdout)
            return True

        except Exception as e:
            logger.error(f"步骤2执行异常: {e}")
            return False

    def run_step3_precision_evaluation(self):
        """步骤3：运行precision_evaluation.py进行精度评估"""
        logger.info("=" * 60)
        logger.info("步骤3：开始运行precision_evaluation.py进行精度评估")
        logger.info("=" * 60)

        try:
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'  # 再次确保
            # 运行precision_evaluation.py
            result = subprocess.run(
                [sys.executable, str(self.base_dir / "precision_evaluation.py")],
                capture_output=True,
                text=True,
                encoding='utf-8',
                env=env,
                cwd=str(self.base_dir)
            )

            if result.returncode != 0:
                logger.error(f"precision_evaluation.py执行失败: {result.stderr}")
                return False

            logger.info("✅ 步骤3完成")
            logger.info("输出信息:")
            logger.info(result.stdout)

            # 读取精度评估结果
            precision_summary_path = self.base_dir / "data" / "groundTruth" / "precision_evaluation_summary.json"
            if precision_summary_path.exists():
                with open(precision_summary_path, 'r', encoding='utf-8') as f:
                    self.precision_result = json.load(f)
                    logger.info(f"精度评估结果已保存到: {precision_summary_path}")

            return True

        except Exception as e:
            logger.error(f"步骤3执行异常: {e}")
            return False

    def run_step4_spatial_storage(self):
        """步骤4：运行spatial_data_storage.py构建空间图谱并存储到数据库"""
        logger.info("=" * 60)
        logger.info("步骤4：开始运行spatial_data_storage.py构建空间图谱并存储到数据库")
        logger.info("=" * 60)

        try:
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'  # 再次确保
            # 寻找验证后的数据文件
            validated_data_file = None
            if self.validated_dir:
                # 在validated_results目录中找最新的merged_data.json
                import glob
                pattern = str(Path(self.validated_dir) / "**" / "*merged_data.json")
                files = glob.glob(pattern, recursive=True)
                if files:
                    validated_data_file = max(files, key=os.path.getctime)  # 最新的文件
                    logger.info(f"使用验证后的数据文件: {validated_data_file}")

            # 构建命令
            cmd = [sys.executable, str(self.base_dir / "spatial_data_storage.py")]
            if validated_data_file:
                cmd.append(validated_data_file)

            logger.info(f"执行命令: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                env=env,
                cwd=str(self.base_dir)
            )

            if result.returncode != 0:
                logger.error(f"spatial_data_storage.py执行失败: {result.stderr}")
                return False

            logger.info("✅ 空间图谱存储完成")
            logger.info("输出信息:")
            logger.info(result.stdout)
            return True

        except Exception as e:
            logger.error(f"空间图谱存储执行异常: {e}")
            return False

    def run_all(self):
        """运行完整的管道"""
        logger.info("🚀 开始执行灾害知识图谱处理管道")
        logger.info(f"基础目录: {self.base_dir}")
        logger.info(f"开始时间: {datetime.now()}")

        steps = [
            ("步骤1: 数据提取", self.run_step1_get_json),
            ("步骤2: 数据验证", self.run_step2_validate),
            ("步骤3: 精度评估", self.run_step3_precision_evaluation),
            ("步骤4: 空间图谱存储", self.run_step4_spatial_storage),
        ]

        results = []

        for step_name, step_func in steps:
            try:
                success = step_func()
                results.append((step_name, success))

                if not success:
                    logger.error(f"❌ {step_name} 失败，管道执行中断")
                    break

            except Exception as e:
                logger.error(f"⚠️ {step_name} 异常: {e}")
                results.append((step_name, False))
                break

        # 总结报告
        logger.info("=" * 60)
        logger.info("📋 管道执行总结")
        logger.info("=" * 60)

        all_success = True
        for step_name, success in results:
            status = "✅ 成功" if success else "❌ 失败"
            logger.info(f"{step_name}: {status}")
            if not success:
                all_success = False

        if all_success:
            logger.info("🎉 所有步骤执行成功！")
        else:
            logger.error("💥 管道执行失败，请检查日志")

        logger.info(f"⏰ 结束时间: {datetime.now()}")
        return all_success

if __name__ == "__main__":
    # 创建管道运行器
    runner = PipelineRunner()

    # 运行完整管道
    success = runner.run_all()

    # 退出码
    sys.exit(0 if success else 1)