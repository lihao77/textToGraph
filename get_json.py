from pathlib import Path
from llmjson import DocumentProcessor


def process_document_safe(doc_path, config_path, template_path, output_dir):
    """健壮的文档处理函数"""

    # 验证文件存在
    for path, name in [
        (doc_path, "文档"),
        (config_path, "配置文件"),
        (template_path, "模板")
    ]:
        if not Path(path).exists():
            raise FileNotFoundError(f"❌ {name}不存在: {path}")

    # 初始化处理器
    processor = DocumentProcessor(
        config_path=str(config_path),
        template_file=str(template_path)
    )

    # 执行处理
    result = processor.process_single_document(
        document_path=str(doc_path),
        base_output_dir=str(output_dir),
        include_tables=False,
        generate_validation_report=False
    )

    return result


# 使用示例
if __name__ == "__main__":
    # 设置控制台编码为UTF-8
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

    try:
        # 使用当前目录下的文件路径
        current_dir = Path(__file__).parent

        result = process_document_safe(
            doc_path=current_dir / "data" / "2020节选.docx",
            config_path=current_dir / "config.json",
            template_path=current_dir / "template.json",
            output_dir=current_dir / "output"
        )

        print(f"✅ 成功！实体数: {result['entities']['total']}")

        # 返回输出目录路径供后续程序使用
        print(f"📁 输出目录: {current_dir / 'output'}")

    except Exception as e:
        print(f"❌ 错误: {e}")
        raise