#!/usr/bin/env python3
"""Filename generation helpers for WalletX CLI output files"""

import os
import random
from datetime import datetime
from typing import Dict, Optional


def generate_default_filename(word_count: int, split_mode: Optional[str] = None, split_params: Optional[Dict] = None) -> str:
    """
    生成默认文件名：助记词数量_分片方式_时分秒+唯一4位随机数.md

    Args:
        word_count: 助记词数量
        split_mode: 分割方式 ("card" 或 "shamir")
        split_params: 分割参数

    Returns:
        str: 生成的文件名
    """
    # 获取当前时间的时分秒
    current_time = datetime.now()
    time_str = current_time.strftime("%H%M%S")

    # 生成4位随机数
    random_num = random.randint(1000, 9999)

    # 基础文件名：助记词数量
    filename_parts = [f"{word_count}words"]

    # 添加分割方式和数量
    if split_mode == "card":
        num_cards = split_params.get("num_cards", 3) if split_params else 3
        filename_parts.append(f"card{num_cards}")
    elif split_mode == "shamir":
        threshold = split_params.get("threshold", 3) if split_params else 3
        total_shares = split_params.get("total_shares", 5) if split_params else 5
        filename_parts.append(f"shamir{threshold}of{total_shares}")
    else:
        filename_parts.append("standard")

    # 添加时分秒+4位随机数
    filename_parts.append(f"{time_str}{random_num}")

    # 组合文件名
    filename = "_".join(filename_parts) + ".md"

    # 确保在dist目录下
    return os.path.join("dist", filename)


def generate_recovery_filename(recovery_type: str = "wallet", original_info: Optional[Dict] = None) -> str:
    """
    生成恢复文件名：*_recovered.md

    Args:
        recovery_type: 恢复类型 ("wallet", "card", "shamir")
        original_info: 原始文件信息

    Returns:
        str: 生成的恢复文件名
    """
    # 获取当前时间的时分秒
    current_time = datetime.now()
    time_str = current_time.strftime("%H%M%S")

    # 生成4位随机数
    random_num = random.randint(1000, 9999)

    if original_info:
        # 如果有原始信息，基于原始文件名生成
        word_count = original_info.get("word_count", 24)
        split_mode = original_info.get("split_mode", "standard")
        split_params = original_info.get("split_params", {})

        filename_parts = [f"{word_count}words"]

        if split_mode == "card":
            num_cards = split_params.get("num_cards", 3)
            filename_parts.append(f"card{num_cards}")
        elif split_mode == "shamir":
            threshold = split_params.get("threshold", 3)
            total_shares = split_params.get("total_shares", 5)
            filename_parts.append(f"shamir{threshold}of{total_shares}")
        else:
            filename_parts.append("standard")

        filename_parts.extend([f"{time_str}{random_num}", "recovered"])
    else:
        # 默认命名方式
        filename_parts = [f"{recovery_type}_recovery", f"{time_str}{random_num}", "recovered"]

    # 组合文件名
    filename = "_".join(filename_parts) + ".md"

    # 确保在dist目录下
    return os.path.join("dist", filename)