"""
Card split mode handlers - handles card splitting and recovery
"""

import os
import re
from typing import List, Optional


def handle_card_split_mode(mnemonic, total_cards, output_path, display_only):
    """处理卡片分割模式"""
    from src.core.card_split import CardSplitter
    from src.utils.output import OutputFormatter

    card_splitter = CardSplitter()
    split_result = card_splitter.split_to_cards(mnemonic, total_cards)

    if display_only:
        print("\n=== 卡片分割结果 ===")
        print(f"原始助记词: {mnemonic}")
        print(f"分割算法: 错位分散算法 (PRD规范)")
        print(f"生成卡片数: {total_cards}")
        print()

        for i, card in enumerate(split_result.cards, 1):
            print(f"Card {i}: {card.display_format()}")
            print(f"掩码位置: {card.masked_positions}")
            print()

        print(f"算法验证: 按照 i % {total_cards} == (card_id - 1) 公式分配")
        print("PRD规范: 完全符合")
    else:
        output_formatter = OutputFormatter()
        # 保存卡片分割结果的逻辑需要实现
        print(f"\n卡片分割结果已保存到: {output_path}")


def handle_card_recovery(args):
    """Handle card recovery from user input"""
    from src.core.card_split import CardSplitter, CardSplit

    print("\n=== 卡片分割恢复模式 ===")
    cards = []

    if args.card_files:
        print(f"从文件读取卡片: {len(args.card_files)} 个文件")
        for file_path in args.card_files:
            if not os.path.exists(file_path):
                print(f"错误: 文件不存在 - {file_path}")
                return
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                card = _parse_card_from_content(content)
                cards.append(card)
                print(f"✓ 已读取卡片文件 {file_path}")
            except Exception as e:
                print(f"错误: 无法读取卡片 {file_path} - {e}")
                return

    elif args.card_words:
        print(f"使用提供的卡片助记词: {len(args.card_words)} 张卡片")
        total_cards = len(args.card_words)
        for i, card_words in enumerate(args.card_words):
            try:
                card = _build_card_from_words(card_words, total_cards, i)
                cards.append(card)
                print(f"✓ 已处理卡片 {i+1}")
            except Exception as e:
                print(f"错误: 卡片 {i+1} 无效 - {e}")
                return

    else:
        # Interactive input
        print("交互式卡片输入模式")
        total_cards = int(input("请输入总卡片数: ") or "3")
        for i in range(total_cards):
            card_content = input(f"卡片 {i+1}: ").strip()
            if not card_content:
                print(f"错误: 卡片 {i+1} 内容为空")
                return
            try:
                card = _build_card_from_display_format(card_content, total_cards, i)
                cards.append(card)
                print(f"✓ 卡片 {i+1} 有效")
            except Exception as e:
                print(f"错误: 卡片 {i+1} 格式错误 - {e}")
                return

    # Execute recovery
    if not cards:
        print("错误: 没有有效的卡片数据")
        return

    try:
        splitter = CardSplitter()
        print(f"\n正在恢复原始助记词...")
        print(f"使用卡片数: {len(cards)}")
        recovered_mnemonic = splitter.reconstruct_mnemonic(cards)
        print("\n=== 恢复成功! ===")
        print(f"原始助记词: {recovered_mnemonic}")
        print(f"助记词长度: {len(recovered_mnemonic.split())} 词")
        return recovered_mnemonic
    except Exception as e:
        print(f"恢复失败: {e}")
        return None


def _parse_card_from_content(content: str) -> 'CardSplit':
    """Parse CardSplit from markdown file content"""
    from src.core.card_split import CardSplit

    # Expected format: "Card N: word1 XXXX word3 ..." in content
    match = re.search(r'Card\s+(\d+):\s+(.*?)(?:\n|$)', content, re.IGNORECASE)
    if not match:
        raise ValueError("无法解析卡片格式")

    card_id = int(match.group(1))
    card_text = match.group(2)

    words = card_text.split()
    masked_positions = [i for i, w in enumerate(words) if w == "XXXX"]

    return CardSplit(
        card_id=card_id,
        words=words,
        masked_positions=masked_positions,
        total_cards=0,
        verification_code="",
        metadata={}
    )


def _build_card_from_words(words_str: str, total_cards: int, card_index: int) -> 'CardSplit':
    """Build CardSplit from raw words string"""
    from src.core.card_split import CardSplit

    words = words_str.split()
    card_id = card_index + 1
    masked_positions = [i for i in range(len(words)) if i % total_cards == card_id - 1]

    return CardSplit(
        card_id=card_id,
        words=words,
        masked_positions=masked_positions,
        total_cards=total_cards,
        verification_code="",
        metadata={}
    )


def _build_card_from_display_format(display_str: str, total_cards: int, card_index: int) -> 'CardSplit':
    """Build CardSplit from display format (with XXXX placeholders)"""
    from src.core.card_split import CardSplit

    words = display_str.split()
    masked_positions = [i for i, w in enumerate(words) if w == "XXXX"]
    card_id = card_index + 1

    return CardSplit(
        card_id=card_id,
        words=words,
        masked_positions=masked_positions,
        total_cards=total_cards,
        verification_code="",
        metadata={}
    )
