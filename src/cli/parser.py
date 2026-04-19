#!/usr/bin/env python3
"""CLI argument parser for WalletX"""

import argparse


def create_argument_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="Web3钱包助记词生成器（英文版）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py --words 24 --output dist/wallet.md
  python main.py --words 12 --networks bitcoin ethereum --addresses 10
  python main.py --split card --card-num 3 --output dist/secure_wallet.md
  python main.py --split shamir --shamir-threshold 3 --shamir-total 5
  python main.py --display-only  # 仅显示，不保存文件
  python main.py --mnemonic "word1 word2 ... word24" --display-only  # 使用指定助记词
  python main.py --mnemonic "your mnemonic here" --output test_wallet.md  # 测试现有助记词
  python main.py --shamir-recover --share-files dist/share1.md dist/share2.md dist/share3.md
  python main.py --shamir-recover --share-mnemonics "word1 word2..." "word3 word4..."
  python main.py --shamir-recover  # 交互式恢复模式
        """,
    )

    # 基本参数
    parser.add_argument(
        "--words",
        type=int,
        choices=[12, 15, 18, 21, 24],
        default=24,
        help="助记词单词数量 (默认: 24)",
    )

    parser.add_argument("--passphrase", type=str, default="", help="可选的密码短语")

    # 新增：支持指定助记词
    parser.add_argument(
        "--mnemonic",
        type=str,
        help="指定助记词（用于测试或使用现有助记词）"
    )

    parser.add_argument(
        "--networks",
        nargs="+",
        default=["bitcoin", "ethereum"],
        help="要生成地址的网络列表",
    )

    parser.add_argument(
        "--addresses", type=int, default=5, help="每个网络生成的地址数量 (默认: 5)"
    )

    parser.add_argument(
        "--output", type=str, default="", help="输出文件路径 (留空则自动生成文件名)"
    )

    # 分割相关参数
    parser.add_argument(
        "--split", choices=["card", "shamir"], help="启用助记词分割模式"
    )

    parser.add_argument(
        "--card-num", type=int, default=3, help="卡片分割的卡片数量 (默认: 3)"
    )

    # 注意：已移除 --card-overlap 参数，因为PRD要求使用错位分散算法，不需要重叠比例

    parser.add_argument(
        "--shamir-threshold", type=int, default=3, help="Shamir分割的恢复阈值 (默认: 3)"
    )

    parser.add_argument(
        "--shamir-total", type=int, default=5, help="Shamir分割的总分片数 (默认: 5)"
    )

    # 其他选项
    parser.add_argument("--interactive", action="store_true", help="启用交互式模式")

    parser.add_argument("--display-only", action="store_true", help="仅在终端显示，不保存文件")

    parser.add_argument("--validate", type=str, help="验证现有助记词的有效性")

    parser.add_argument("--list-networks", action="store_true", help="列出支持的网络")

    parser.add_argument(
        "--shamir-recover", action="store_true", help="从Shamir分片恢复原始助记词"
    )

    parser.add_argument(
        "--share-files", nargs="+", help="Shamir分片文件路径列表"
    )

    parser.add_argument(
        "--share-mnemonics", nargs="+", help="直接提供Shamir分片助记词列表"
    )

    parser.add_argument(
        "--card-recover", action="store_true", help="从卡片分割恢复原始助记词"
    )

    parser.add_argument(
        "--card-files", nargs="+", help="卡片分割文件路径列表"
    )

    parser.add_argument(
        "--card-words", nargs="+", help="直接提供卡片助记词列表"
    )

    return parser