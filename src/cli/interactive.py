"""交互式模式模块"""

import sys
from typing import Dict

from cli.utils.filenames import generate_default_filename


def prompt_missing_params(args) -> Dict:
    """
    当命令行参数不完整时，提示用户补充必要的参数

    Args:
        args: 已解析的命令行参数

    Returns:
        Dict: 完整的参数配置
    """
    print("🔐 WalletX 钱包生成器 - 参数配置")
    print("=" * 50)

    # 1. 助记词长度
    word_count = args.words
    if not word_count or word_count == 24:  # 如果是默认值，询问用户是否要更改
        print("\n📝 助记词长度配置")
        print("选项: 12词(日常) | 15词(增强) | 18词(高级) | 21词(企业) | 24词(最高)")
        choice = input(f"选择助记词长度 [12/15/18/21/24] (当前: {word_count}): ").strip()
        if choice and choice.isdigit() and int(choice) in [12, 15, 18, 21, 24]:
            word_count = int(choice)
            print(f"✅ 已设置为 {word_count} 词")
        else:
            print(f"✅ 保持默认设置 {word_count} 词")

    # 1.5. 助记词来源选择
    mnemonic = args.mnemonic
    if not mnemonic:
        print("\n🎯 助记词来源配置")
        print("选项:")
        print("  1. 生成新助记词 (推荐)")
        print("  2. 使用指定助记词 (测试或恢复用)")

        choice = input("选择助记词来源 [1/2] (默认: 1): ").strip() or "1"

        if choice == "2":
            mnemonic = input(f"请输入 {word_count} 词助记词 (空格分隔): ").strip()
            if mnemonic:
                # 简单验证词数
                words = mnemonic.split()
                if len(words) != word_count:
                    print(f"⚠️ 警告: 输入了 {len(words)} 个词，但设置为 {word_count} 词")
                    word_count = len(words)  # 更新词数以匹配实际输入
                print(f"✅ 将使用指定的 {len(words)} 词助记词")
            else:
                print("✅ 输入为空，将生成新助记词")
                mnemonic = None
        else:
            print("✅ 将生成新助记词")
    else:
        print(f"✅ 使用命令行指定的助记词")

    # 2. 密码短语配置
    passphrase = args.passphrase
    if not passphrase:
        print("\n🔒 密码短语配置")
        print("密码短语是可选的额外安全层，即使有人获得您的助记词，")
        print("没有密码短语也无法访问您的钱包。")
        use_passphrase = input("是否使用密码短语? [y/N]: ").lower().startswith("y")
        if use_passphrase:
            passphrase = input("请输入密码短语: ")
            print("✅ 已设置密码短语")
        else:
            print("✅ 不使用密码短语")
    else:
        print("✅ 使用命令行指定的密码短语")

    # 3. 分割方式
    split_mode = args.split
    split_params = {}

    if not split_mode:
        print("\n🔐 分割方式配置")
        print("选项:")
        print("  1. 无分割 - 标准助记词")
        print("  2. 卡片分割 - 错位分散，需要所有卡片")
        print("  3. Shamir分割 - 门限秘密，灵活恢复")

        choice = input("选择分割方式 [1/2/3] (默认: 1): ").strip() or "1"

        if choice == "2":
            split_mode = "card"
            print("\n🃏 卡片分割配置")
            num_cards = input(f"卡片数量 [2-{word_count}] (默认: {args.card_num}): ").strip()
            if num_cards and num_cards.isdigit():
                num_cards = int(num_cards)
                if 2 <= num_cards <= word_count:
                    split_params = {"num_cards": num_cards}
                else:
                    print(f"❌ 卡片数量超出范围，使用默认值 {args.card_num}")
                    split_params = {"num_cards": args.card_num}
            else:
                split_params = {"num_cards": args.card_num}
            print(f"✅ 将生成 {split_params['num_cards']} 张卡片")

        elif choice == "3":
            split_mode = "shamir"
            print("\n🔀 Shamir分割配置")
            threshold = input(f"恢复阈值 (默认: {args.shamir_threshold}): ").strip()
            total_shares = input(f"总分片数 (默认: {args.shamir_total}): ").strip()

            if threshold and threshold.isdigit():
                threshold = int(threshold)
            else:
                threshold = args.shamir_threshold

            if total_shares and total_shares.isdigit():
                total_shares = int(total_shares)
            else:
                total_shares = args.shamir_total

            if threshold > total_shares:
                print(f"❌ 阈值不能大于总分片数，调整阈值为 {total_shares}")
                threshold = total_shares

            split_params = {"threshold": threshold, "total_shares": total_shares}
            print(f"✅ 将生成 {total_shares} 个分片，需要 {threshold} 个分片恢复")
        else:
            print("✅ 将生成标准助记词（无分割）")
    else:
        # 如果已指定分割模式，使用命令行参数
        if split_mode == "card":
            split_params = {"num_cards": args.card_num}
        elif split_mode == "shamir":
            split_params = {"threshold": args.shamir_threshold, "total_shares": args.shamir_total}

    # 4. 输出选项（如果没有指定output且不是display-only）
    display_only = args.display_only
    output_file = args.output

    if not display_only and not output_file:
        print("\n💾 输出配置")
        print("选项:")
        print("  1. 自动生成文件名")
        print("  2. 自定义文件路径")
        print("  3. 仅显示不保存")

        choice = input("选择输出方式 [1/2/3] (默认: 1): ").strip() or "1"

        if choice == "2":
            output_file = input("输入文件路径: ").strip()
            if not output_file:
                output_file = generate_default_filename(word_count, split_mode, split_params)
                print(f"✅ 使用自动生成的文件名: {output_file}")
        elif choice == "3":
            display_only = True
            print("✅ 将仅在终端显示结果")
        else:
            output_file = generate_default_filename(word_count, split_mode, split_params)
            print(f"✅ 自动生成文件名: {output_file}")

    # 返回完整配置
    return {
        "word_count": word_count,
        "passphrase": passphrase,
        "networks": args.networks,
        "address_count": args.addresses,
        "split_mode": split_mode,
        "split_params": split_params,
        "output_file": output_file,
        "display_only": display_only,
        "mnemonic": mnemonic,  # 添加助记词参数
    }


def interactive_mode() -> Dict:
    """交互式模式 - 增强版本"""
    from src.core.derivation import KeyDerivation

    print("🔐 Web3钱包助记词生成器 - 交互式模式（英文版）")
    print("=" * 60)

    # 1. 助记词长度选择
    print("\n📝 助记词配置")
    print("支持的助记词长度:")
    print("  12词 - 128位熵，适合日常使用")
    print("  15词 - 160位熵，增强安全性")
    print("  18词 - 192位熵，高安全性")
    print("  21词 - 224位熵，企业级安全")
    print("  24词 - 256位熵，最高安全性")

    word_count = int(input("\n选择助记词长度 [12/15/18/21/24] (默认: 24): ") or "24")
    if word_count not in [12, 15, 18, 21, 24]:
        print("❌ 无效的助记词长度，使用默认值 24")
        word_count = 24
    print(f"✅ 已选择 {word_count} 词助记词")

    # 2. 密码短语
    print("\n🔒 密码短语配置")
    use_passphrase = input("是否使用密码短语 (增加额外安全层)? [y/N]: ").lower().startswith("y")
    passphrase = ""
    if use_passphrase:
        passphrase = input("请输入密码短语: ")
        print("✅ 已设置密码短语")

    # 3. 网络选择
    print("\n🌐 网络配置")
    kd = KeyDerivation(b"\x00" * 64)  # 临时实例用于获取支持的网络
    networks = kd.get_supported_networks()
    print(f"支持的网络: {', '.join(networks)}")
    selected_networks = input("选择网络 (空格分隔，默认: bitcoin ethereum): ").split()
    if not selected_networks:
        selected_networks = ["bitcoin", "ethereum"]
    print(f"✅ 已选择网络: {', '.join(selected_networks)}")

    # 4. 地址数量
    address_count = int(input("每个网络生成地址数量 (默认: 5): ") or "5")
    print(f"✅ 每个网络将生成 {address_count} 个地址")

    # 5. 分割模式配置
    print("\n🔐 分割方式配置")
    print("分割选项:")
    print("  1. 无分割 - 标准助记词输出")
    print("  2. 卡片分割 - 错位分散算法，需要所有卡片恢复")
    print("  3. Shamir分割 - 门限秘密共享，灵活恢复方案")

    split_choice = input("选择分割方式 [1/2/3] (默认: 1): ") or "1"

    split_mode = None
    split_params = {}

    if split_choice == "2":
        print("\n🃏 卡片分割配置")
        print("推荐配置:")
        print("  3卡片 - 个人使用，简单备份")
        print("  4卡片 - 家庭使用，分散风险")
        print("  6卡片 - 企业使用，多地备份")

        split_mode = "card"
        num_cards = int(input("卡片数量 [3-6] (默认: 3): ") or "3")
        if num_cards < 2 or num_cards > word_count:
            print(f"❌ 卡片数量应在 2-{word_count} 之间，使用默认值 3")
            num_cards = 3
        split_params = {"num_cards": num_cards}
        print(f"✅ 将使用错位分散算法分割为 {num_cards} 张卡片")

    elif split_choice == "3":
        print("\n🔀 Shamir分割配置")
        print("推荐配置:")
        print("  3/5 - 需要3个分片，总共5个分片")
        print("  5/7 - 需要5个分片，总共7个分片")
        print("  2/3 - 需要2个分片，总共3个分片")

        split_mode = "shamir"
        threshold = int(input("恢复阈值 (默认: 3): ") or "3")
        total_shares = int(input("总分片数 (默认: 5): ") or "5")

        if threshold > total_shares:
            print(f"❌ 阈值不能大于总分片数，调整为 {total_shares}/{total_shares}")
            threshold = total_shares

        split_params = {"threshold": threshold, "total_shares": total_shares}
        print(f"✅ 将生成 {total_shares} 个分片，需要 {threshold} 个分片恢复")
    else:
        print("✅ 将生成标准助记词（无分割）")

    # 6. 输出配置
    print("\n💾 输出配置")
    print("输出选项:")
    print("  1. 保存到文件 (自动命名)")
    print("  2. 保存到文件 (自定义路径)")
    print("  3. 仅在终端显示 (不保存文件)")

    output_choice = input("选择输出方式 [1/2/3] (默认: 1): ") or "1"

    display_only = False
    output_file = ""

    if output_choice == "3":
        display_only = True
        print("💡 选择了仅显示模式，不会保存文件")
    elif output_choice == "2":
        output_file = input("输入自定义文件路径 (例: dist/my_wallet.md): ")
        if not output_file:
            output_file = generate_default_filename(word_count, split_mode, split_params)
        print(f"✅ 将保存到: {output_file}")
    else:
        # 自动生成文件名
        output_file = generate_default_filename(word_count, split_mode, split_params)
        print(f"✅ 将自动保存到: {output_file}")

    # 7. 配置确认
    print("\n" + "=" * 60)
    print("📋 配置总结")
    print("=" * 60)
    print(f"助记词长度: {word_count} 词")
    print(f"密码短语: {'是' if passphrase else '否'}")
    print(f"目标网络: {', '.join(selected_networks)}")
    print(f"地址数量: {address_count} 个/网络")

    if split_mode == "card":
        print(f"分割方式: 卡片分割 ({split_params['num_cards']} 张卡片)")
    elif split_mode == "shamir":
        print(f"分割方式: Shamir分割 ({split_params['threshold']}/{split_params['total_shares']})")
    else:
        print("分割方式: 无分割")

    if display_only:
        print("输出方式: 仅显示")
    else:
        print(f"输出文件: {output_file}")

    print("=" * 60)

    confirm = input("\n确认以上配置? [Y/n]: ").lower()
    if confirm.startswith('n'):
        print("❌ 用户取消操作")
        sys.exit(0)

    print("🚀 开始生成钱包...")

    return {
        "word_count": word_count,
        "passphrase": passphrase,
        "networks": selected_networks,
        "address_count": address_count,
        "split_mode": split_mode,
        "split_params": split_params,
        "output_file": output_file,
        "display_only": display_only,
        "mnemonic": None,  # 交互式模式生成新助记词，不使用指定助记词
    }
