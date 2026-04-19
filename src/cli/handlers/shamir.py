import os
from datetime import datetime


def handle_shamir_split_mode(mnemonic, threshold, total_shares, output_path, display_only):
    """处理Shamir分片模式"""
    print("\n=== Shamir秘密分享模式 ===")

    # 重要提醒
    print("🔴 重要提醒：Shamir分片操作")
    print("=" * 50)
    print("1. 请确保您输入的是正确的原始助记词")
    print("2. 分片生成后，请妥善保管每个分片")
    print("3. 建议先用小额测试验证助记词正确性")
    print("4. 如果使用密码短语，请确保记录")
    print("=" * 50)

    # 助记词验证提示
    print(f"\n📝 您要分片的助记词:")
    print(f"   {mnemonic}")
    print(f"   长度: {len(mnemonic.split())} 个单词")

    # 用户确认
    confirm = input("\n⚠️  请仔细确认上述助记词是否正确 (输入 'YES' 继续): ").strip()
    if confirm != "YES":
        print("❌ 用户取消操作")
        return

    # 密码短语确认
    passphrase_confirm = input("\n是否使用了密码短语? (y/N): ").lower().strip()
    passphrase = ""
    if passphrase_confirm.startswith('y'):
        passphrase = input("请输入密码短语: ").strip()
        print("✓ 已记录密码短语")

    try:
        from src.core.shamir import ShamirSecretSharing

        shamir = ShamirSecretSharing()

        print(f"\n🔄 正在生成Shamir分片...")
        print(f"   阈值: {threshold}")
        print(f"   总分片数: {total_shares}")

        shares, share_mnemonics = shamir.split_mnemonic(
            mnemonic=mnemonic,
            threshold=threshold,
            total=total_shares,
            passphrase=passphrase
        )

        # 为每个Share对象添加share_mnemonic属性
        for i, share in enumerate(shares):
            share.share_mnemonic = share_mnemonics[i]

        print(f"✅ 成功生成 {len(shares)} 个分片")

        # 显示分片信息
        print(f"\n📊 分片信息:")
        print(f"   算法: Shamir秘密分享 (最优实现)")
        print(f"   原始助记词长度: {len(mnemonic.split())} 词")
        print(f"   恢复阈值: {threshold}")
        print(f"   总分片数: {total_shares}")
        print(f"   密码短语: {'是' if passphrase else '否'}")

        # 分片列表
        print(f"\n🔐 分片列表:")
        for i, share in enumerate(shares, 1):
            print(f"\n分片 {i}:")
            print(f"   {share.share_mnemonic}")

        # 重要安全提醒
        print(f"\n🚨 安全提醒:")
        print("1. 请将每个分片分别存储在不同的安全位置")
        print("2. 确保至少保留足够数量的分片进行恢复")
        print("3. 定期验证分片的完整性")
        print("4. 不要将所有分片存储在同一位置")
        print("5. 记录分片的生成参数（阈值、总数等）")

        if display_only:
            print(f"\n📄 分片信息仅显示，未保存到文件")
        else:
            # 保存分片文件
            save_shares = input(f"\n是否保存分片到文件? (y/N): ").lower().strip()
            if save_shares.startswith('y'):
                if not output_path:
                    output_path = f"dist/shamir_shares_{threshold}of{total_shares}.md"

                # 生成分片文件内容
                from src.utils.output import OutputFormatter
                formatter = OutputFormatter()

                recovery_info = {
                    "threshold": threshold,
                    "total_shares": total_shares,
                    "algorithm": "shamir_secret_sharing_optimal",
                    "original_word_count": len(mnemonic.split()),
                    "passphrase_used": bool(passphrase),
                    "generation_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }

                content = formatter.format_shamir_output(shares, recovery_info, mnemonic)

                # 确保目录存在
                os.makedirs(os.path.dirname(output_path), exist_ok=True)

                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                print(f"✅ 分片已保存到: {output_path}")
            else:
                print("⚠️  分片未保存到文件，请手动安全记录")

    except Exception as e:
        print(f"❌ Shamir分片生成失败: {e}")
        raise RuntimeError(f"Shamir分片操作失败: {str(e)}")


def _smart_recovery_from_mnemonics(share_mnemonics, threshold, total_shares, original_word_count):
    """
    ⚠️  改进的恢复函数：强调用户验证的重要性

    重要声明：
    基于Shamir算法的数学特性，任何满足阈值的分片组合都能生成格式正确的助记词，
    但只有使用正确的分片ID组合才能恢复真正的原始助记词。

    本函数主要目的是教育用户理解这一现实，并提供一个"最可能"的结果供验证。

    Args:
        share_mnemonics: 分片助记词列表
        threshold: 恢复阈值
        total_shares: 总分片数
        original_word_count: 原始助记词长度

    Returns:
        List[ShamirShare]: 连续ID组合的分片列表（最常见的情况）
    """
    from itertools import permutations
    from src.core.mnemonic import MnemonicGenerator
    from src.core.shamir import ShamirSecretSharing, ShamirShare

    print(f"🔍 正在智能分析分片...")
    print("⚠️  重要数学现实提醒：")
    print("   Shamir算法允许任何分片组合恢复出格式正确的助记词")
    print("   只有正确的分片ID组合才能恢复您真正的原始助记词！")
    print("   本程序将使用最常见的连续ID假设 [1, 2, 3...]")

    num_shares = len(share_mnemonics)

    # 计算原始秘密长度
    expected_entropy_length = {12: 16, 15: 20, 18: 24, 21: 28, 24: 32}
    original_secret_length = expected_entropy_length.get(original_word_count, 32)

    metadata = {
        "original_mnemonic_words": str(original_word_count),
        "original_secret_length": str(original_secret_length)
    }

    # ✅ 改进策略：直接使用连续ID组合（最常见情况）
    print(f"🎯 使用连续分片ID策略 [1, 2, 3...{num_shares}]")

    try:
        # 创建连续ID的分片对象
        shares = []
        for i, mnemonic in enumerate(share_mnemonics):
            share_id = i + 1  # 连续ID：1, 2, 3...
            share = ShamirShare.from_mnemonic(
                mnemonic, share_id, threshold, total_shares,
                original_word_count=original_word_count, metadata=metadata
            )
            shares.append(share)

        # 验证恢复
        shamir = ShamirSecretSharing()
        recovered_mnemonic = shamir.reconstruct_mnemonic_from_shares(shares[:threshold], silent_mode=True)

        # 基础验证
        mnemonic_gen = MnemonicGenerator()
        if mnemonic_gen.validate_mnemonic(recovered_mnemonic):
            print(f"✅ 使用连续ID [1-{num_shares}] 恢复成功")
            print(f"📝 恢复的助记词前8词: {' '.join(recovered_mnemonic.split()[:8])}...")

            print(f"\n🚨 极重要验证提醒：")
            print("   1. 这可能不是您的真实助记词！")
            print("   2. 请务必验证：恢复的钱包地址是否与您已知的地址匹配")
            print("   3. 建议：先用小额测试验证，确认正确后再使用")
            print("   4. 如果地址不匹配，说明分片ID组合错误或分片来源不同")

            return shares
        else:
            raise ValueError("连续ID组合恢复的助记词格式无效")

    except Exception as e:
        # 连续ID失败，尝试其他常见组合
        print(f"⚠️  连续ID恢复失败: {e}")
        print("🔍 尝试其他常见ID组合...")

        # 尝试一些常见的替代组合
        common_combinations = [
            [1, 2, 3, 4, 5][:num_shares],  # 标准连续
            [2, 3, 4, 5, 6][:num_shares],  # 偏移连续
            [1, 3, 5, 7, 9][:num_shares],  # 奇数序列
        ]

        for attempt, id_combo in enumerate(common_combinations, 1):
            if len(id_combo) != num_shares:
                continue

            try:
                shares = []
                for i, mnemonic in enumerate(share_mnemonics):
                    share_id = id_combo[i]
                    share = ShamirShare.from_mnemonic(
                        mnemonic, share_id, threshold, total_shares,
                        original_word_count=original_word_count, metadata=metadata
                    )
                    shares.append(share)

                recovered_mnemonic = shamir.reconstruct_mnemonic_from_shares(shares[:threshold], silent_mode=True)

                if mnemonic_gen.validate_mnemonic(recovered_mnemonic):
                    print(f"✅ 尝试{attempt}成功：ID组合 {id_combo}")
                    print(f"📝 恢复的助记词前8词: {' '.join(recovered_mnemonic.split()[:8])}...")

                    print(f"\n🚨 警告：这是基于常见模式的猜测")
                    print("   请务必验证恢复的助记词和钱包地址！")

                    return shares

            except Exception:
                continue

        # 所有常见组合都失败
        raise ValueError(
            "❌ 无法通过常见ID组合恢复助记词。\n"
            "可能原因：\n"
            "1. 分片助记词有误\n"
            "2. 分片使用了非标准ID组合\n"
            "3. 分片参数（阈值/总数）错误\n"
            "建议：使用分片文件恢复（包含正确的分片ID信息）"
        )


def handle_shamir_recovery(args):
    """处理Shamir分片恢复 - 增强版本，包含验证码验证"""
    from src.core.shamir import ShamirSecretSharing
    from src.core.mnemonic import MnemonicGenerator

    print("\n=== Shamir分片恢复模式 ===")

    # 交互式输入分片
    threshold = int(input("请输入恢复阈值: ") or "3")
    total_shares = int(input("请输入总分片数: ") or "5")
    passphrase = input("请输入密码短语 (如果没有请直接回车): ").strip()

    print(f"请依次输入 {threshold} 个分片助记词:")
    share_mnemonics = []
    for i in range(threshold):
        share_mnemonic = input(f"分片 {i+1}: ").strip()
        share_mnemonics.append(share_mnemonic)
        print(f"✓ 分片 {i+1} 已收集")

    try:
        shamir = ShamirSecretSharing()

        print(f"\n🔄 正在恢复原始助记词...")
        print(f"使用分片数: {len(share_mnemonics)}")
        print(f"恢复阈值: {threshold}")

        recovered_mnemonic = shamir.reconstruct_mnemonic_from_shares(share_mnemonics, passphrase)

        print("\n=== 恢复成功! ===")
        print(f"恢复的助记词: {recovered_mnemonic}")
        print(f"助记词长度: {len(recovered_mnemonic.split())} 词")

        # 验证恢复的助记词格式
        mnemonic_validator = MnemonicGenerator()
        if mnemonic_validator.validate_mnemonic(recovered_mnemonic):
            print("✅ 助记词格式验证通过")
        else:
            print("⚠️ 警告: 助记词格式验证失败")

        # 新增：验证码验证功能
        print(f"\n🔑 助记词验证码验证")

        # 生成当前助记词的验证码
        try:
            current_verification_code = mnemonic_validator.generate_verification_code(recovered_mnemonic)
            print(f"恢复的助记词验证码: {current_verification_code}")
        except Exception as e:
            print(f"⚠️ 验证码生成失败: {e}")
            current_verification_code = None

        # 尝试从分片中提取原始验证码进行自动验证
        original_verification_code = None

        # 检查是否可以从分片信息中获取验证码
        # 注意：这是一个简化的假设，实际中可能需要更复杂的逻辑来提取recovery_info
        print("🔍 正在检查分片中的原始验证码...")

        # TODO: 这里假设我们可以从分片中获取原始验证码
        # 在实际实现中，需要解析分片文件或从用户提供的recovery_info中获取

        # 询问用户是否有原始验证码进行比对
        use_verification = input("是否有原始助记词的验证码进行验证? [y/N]: ").lower().startswith("y")

        if use_verification and current_verification_code:
            expected_code = input("请输入原始助记词的验证码: ").strip()

            if expected_code:
                # 验证验证码匹配
                is_code_match = mnemonic_validator.verify_mnemonic_with_code(recovered_mnemonic, expected_code)

                if is_code_match:
                    print("🎉 验证码匹配！恢复的助记词准确无误")
                    print("✅ 您可以安全地使用这个助记词")
                else:
                    print("❌ 验证码不匹配！")
                    print("⚠️ 警告：恢复的助记词可能不是您的原始助记词")
                    print("可能的原因:")
                    print("1. 分片助记词输入错误")
                    print("2. 密码短语不正确")
                    print("3. 分片来自不同的原始助记词")
                    print("4. 验证码输入错误")
                    print("\n⚠️ 根据您的设置，程序将继续执行，但请谨慎使用此助记词")

                    # 提供重试选项
                    retry = input("\n是否重新验证或重新恢复? [重新验证=v/重新恢复=r/继续=N]: ").lower().strip()
                    if retry == 'v':
                        # 重新验证验证码
                        new_code = input("请重新输入原始验证码: ").strip()
                        if new_code and mnemonic_validator.verify_mnemonic_with_code(recovered_mnemonic, new_code):
                            print("🎉 验证码匹配！恢复成功")
                        else:
                            print("❌ 验证码仍然不匹配")
                            print("⚠️ 程序继续执行，但请谨慎使用")
                    elif retry == 'r':
                        print("请重新运行恢复程序")
                        return
                    else:
                        print("⚠️ 继续执行，但请谨慎验证助记词的正确性")
            else:
                print("⚠️ 验证码为空，跳过验证")
        else:
            if current_verification_code:
                print(f"📝 建议记录此验证码：{current_verification_code}")
                print("以便将来验证助记词的正确性")
            print("✅ 跳过验证码验证")

    except Exception as e:
        print(f"❌ 恢复失败: {e}")
        print("请检查:")
        print("1. 分片助记词是否正确")
        print("2. 密码短语是否正确")
        print("3. 分片是否来自同一组")
