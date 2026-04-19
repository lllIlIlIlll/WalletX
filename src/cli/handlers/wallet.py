#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WalletGenerator class for generating Web3 wallet mnemonics, seeds, and addresses.
"""

from typing import Dict, List, Optional

from src.core.derivation import KeyDerivation
from src.core.mnemonic import MnemonicGenerator
from src.core.seed import SeedGenerator
from src.utils.output import OutputFormatter
from src.utils.validation import MnemonicValidator
from src.utils.wordlists import WordlistManager


class WalletGenerator:
    """
    Web3钱包助记词生成器主类
    """

    def __init__(self):
        """初始化生成器"""
        self.validator = MnemonicValidator()
        self.formatter = OutputFormatter()
        self.wordlist_manager = WordlistManager()

    def generate_wallet(
        self,
        word_count: int = 24,
        passphrase: str = "",
        networks: List[str] = None,
        address_count: int = 5,
        split_mode: Optional[str] = None,
        split_params: Optional[Dict] = None,
        mnemonic: Optional[str] = None,  # 新增：支持指定助记词
    ) -> Dict:
        """
        生成钱包信息，包括助记词、种子、私钥和地址

        Args:
            word_count (int): 助记词单词数量
            passphrase (str): 密码短语
            networks (List[str]): 要生成地址的网络列表
            address_count (int): 每个网络生成的地址数量
            split_mode (Optional[str]): 分割模式 ('card' 或 'shamir')
            split_params (Optional[Dict]): 分割参数
            mnemonic (Optional[str]): 指定的助记词（如果提供则不生成新的）

        Returns:
            Dict: 包含助记词、种子、地址等信息的字典
        """
        try:
            # 使用英文语言初始化助记词生成器
            self.mnemonic_generator = MnemonicGenerator("english")

            # 生成或使用指定的助记词
            if mnemonic:
                # 验证提供的助记词
                print(f"🔍 使用指定的助记词...")
                validation_result = self.validator.comprehensive_validate(mnemonic)
                if not validation_result["is_valid"]:
                    errors = validation_result.get("errors", ["未知错误"])
                    raise ValueError(f"指定的助记词验证失败: {'; '.join(errors)}")
                print(f"✅ 助记词验证通过")
            else:
                # 生成新助记词
                print(f"🎲 生成新的 {word_count} 词助记词...")
                entropy_bits = {12: 128, 15: 160, 18: 192, 21: 224, 24: 256}[word_count]
                mnemonic = self.mnemonic_generator.generate_mnemonic(entropy_bits)

                # 验证生成的助记词
                validation_result = self.validator.comprehensive_validate(mnemonic)
                if not validation_result["is_valid"]:
                    errors = validation_result.get("errors", ["未知错误"])
                    raise ValueError(f"生成的助记词验证失败: {'; '.join(errors)}")
                print(f"✅ 助记词生成成功")

            # 生成EMVC验证码
            print(f"🔑 正在生成助记词验证码...")
            try:
                verification_code = self.mnemonic_generator.generate_verification_code(mnemonic)
                verification_info = self.mnemonic_generator.get_verification_code_info(verification_code)
                print(f"✅ 验证码生成成功: {verification_code}")
                print(f"   验证码说明: {verification_info['description']}")
            except Exception as e:
                print(f"⚠️ 验证码生成失败: {e}")
                verification_code = None
                verification_info = None

            # 生成种子
            seed = SeedGenerator.mnemonic_to_seed(mnemonic, passphrase)
            seed_hex = seed.hex()

            # 生成主密钥和派生地址
            key_derivation = KeyDerivation(seed)
            master_key_info = key_derivation.get_master_key_info()

            # 生成各网络地址
            networks = networks or ["bitcoin", "ethereum"]
            addresses = {}
            failed_networks = []
            for network in networks:
                try:
                    addresses[network] = key_derivation.derive_addresses(
                        network, address_count
                    )
                    print(f"✅ {network} 网络生成 {len(addresses[network])} 个地址")
                except ValueError as e:
                    failed_networks.append(network)
                    print(f"❌ 警告: 无法为网络 {network} 生成地址: {e}")
                except Exception as e:
                    failed_networks.append(network)
                    print(f"❌ 错误: 网络 {network} 地址生成失败: {e}")

            # 如果所有网络都失败，抛出异常
            if not addresses:
                raise RuntimeError(f"所有网络地址生成失败: {failed_networks}")

            # 如果部分网络失败，给出警告
            if failed_networks:
                print(f"⚠️ 以下网络地址生成失败，但其他网络正常: {failed_networks}")

            # 生成参数信息（如果使用了指定助记词，word_count应该根据实际词数更新）
            actual_word_count = len(mnemonic.split()) if mnemonic else word_count
            entropy_bits = {12: 128, 15: 160, 18: 192, 21: 224, 24: 256}.get(actual_word_count, 256)

            generation_params = {
                "word_count": actual_word_count,
                "entropy_bits": entropy_bits,
                "language": "english",
                "passphrase": bool(passphrase),
                "address_count": address_count,
                "networks": networks,
                "split_mode": split_mode,
                "split_params": split_params,
                "mnemonic_source": "specified" if mnemonic else "generated",
            }

            # 处理分割模式
            split_info = None
            if split_mode:
                # ✅ 修复：确保密码短语被传递到分片生成
                split_params_with_passphrase = (split_params or {}).copy()
                split_params_with_passphrase["passphrase"] = passphrase
                split_info = self._handle_split_mode(
                    mnemonic, split_mode, split_params_with_passphrase
                )

            return {
                "mnemonic": mnemonic,
                "verification_code": verification_code,
                "verification_info": verification_info,
                "seed_hex": seed_hex,
                "master_key_info": master_key_info,
                "addresses": addresses,
                "generation_params": generation_params,
                "split_info": split_info,
                "validation_result": validation_result,
            }

        except Exception as e:
            raise RuntimeError(f"钱包生成失败: {str(e)}")

    def _handle_split_mode(
        self, mnemonic: str, split_mode: str, split_params: Dict
    ) -> Dict:
        """
        处理分割模式

        Args:
            mnemonic (str): 助记词
            split_mode (str): 分割模式
            split_params (Dict): 分割参数

        Returns:
            Dict: 分割信息
        """
        if split_mode == "card":
            return self._handle_card_split(mnemonic, split_params)
        elif split_mode == "shamir":
            return self._handle_shamir_split(mnemonic, split_params)
        else:
            raise ValueError(f"不支持的分割模式: {split_mode}")

    def _handle_card_split(self, mnemonic: str, params: Dict) -> Dict:
        """处理卡片分割 - 按PRD错位分散算法"""
        from src.core.card_split import CardSplitter

        splitter = CardSplitter()
        num_cards = params.get("num_cards", 3)

        # 按PRD要求，使用错位分散算法（不再使用overlap_ratio）
        split_result = splitter.split_to_cards(mnemonic, num_cards)
        security_info = splitter.estimate_security(split_result.cards)

        return {
            "mode": "card",
            "type": "card",
            "cards": split_result.cards,
            "card_images": [],  # 如果需要可以后续添加
            "instructions": split_result.instructions,
            "security_info": security_info,
            "card_count": num_cards,
            "total_shares": num_cards,
            "threshold": num_cards,  # 卡片分割需要所有卡片
            "algorithm": "staggered_dispersion_prd_compliant",
        }

    def _handle_shamir_split(self, mnemonic: str, params: Dict) -> Dict:
        """处理Shamir分片生成 - 最优实现"""
        try:
            from src.core.shamir import ShamirSecretSharing

            shamir = ShamirSecretSharing()
            threshold = params.get("threshold", 3)
            total_shares = params.get("total_shares", 5)
            passphrase = params.get("passphrase", "")

            print(f"\n🔐 正在生成Shamir分片...")
            print(f"   阈值: {threshold}")
            print(f"   总分片数: {total_shares}")

            # 使用最优的分片方法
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

            # 生成原始助记词的验证码
            print(f"🔑 正在生成原始助记词验证码...")
            try:
                original_verification_code = self.mnemonic_generator.generate_verification_code(mnemonic)
                print(f"✅ 原始验证码: {original_verification_code}")
            except Exception as e:
                print(f"⚠️ 验证码生成失败: {e}")
                original_verification_code = None

            # 显示分片信息
            print(f"\n📊 分片信息:")
            print(f"   算法: Shamir秘密分享 (最优实现)")
            print(f"   原始助记词长度: {len(mnemonic.split())} 词")
            print(f"   恢复阈值: {threshold}")
            print(f"   总分片数: {total_shares}")
            print(f"   密码短语: {'是' if passphrase else '否'}")
            if original_verification_code:
                print(f"   原始验证码: {original_verification_code}")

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

            # 立即验证分片的正确性 - 使用最优算法
            print(f"\n🔍 验证分片正确性...")
            try:
                recovered_mnemonic = shamir.recover_mnemonic(
                    share_mnemonics=share_mnemonics[:threshold],
                    mnemonic=mnemonic,
                    passphrase=passphrase
                )

                if recovered_mnemonic != mnemonic:
                    raise ValueError("❌ 分片验证失败：恢复的助记词与原始助记词不匹配")

                print("✅ Shamir分片验证成功: 恢复测试通过")

            except Exception as e:
                print(f"❌ 分片验证失败: {str(e)}")
                # 不再使用临时绕过，而是抛出真实错误
                raise ValueError(f"Shamir算法验证失败: {str(e)}")

            # 构建返回数据
            return {
                "type": "shamir",
                "algorithm": "shamir_secret_sharing_optimal",
                "threshold": threshold,
                "total_shares": total_shares,
                "shares": shares,  # 返回带有share_mnemonic属性的Share对象列表
                "recovery_info": {
                    "threshold": threshold,
                    "total_shares": total_shares,
                    "algorithm": "shamir_secret_sharing_optimal",
                    "passphrase_used": bool(passphrase),
                    "original_word_count": len(mnemonic.split()),
                    "security_level": "高",
                    "original_verification_code": original_verification_code
                }
            }

        except Exception as e:
            print(f"❌ Shamir分片失败: {str(e)}")
            raise

    def save_output(self, wallet_info: Dict, output_file: str, require_confirmation: bool = True) -> None:
        """
        保存输出文件 - 需要人为确认

        Args:
            wallet_info (Dict): 钱包信息
            output_file (str): 输出文件路径
            require_confirmation (bool): 是否需要用户确认
        """
        try:
            # 显示敏感信息警告
            print("\n" + "=" * 60)
            print("⚠️  重要安全警告")
            print("=" * 60)
            print("即将保存的文件包含敏感的助记词信息！")
            print("助记词可以完全控制您的钱包和资金。")
            print(f"目标文件: {output_file}")
            print("")
            print("安全建议:")
            print("- 确保在安全的离线环境中操作")
            print("- 确保文件保存在加密的存储设备上")
            print("- 保存后立即备份到多个安全位置")
            print("- 永远不要在联网设备上长期保存")
            print("=" * 60)

            if require_confirmation:
                # 第一次确认 - 基本同意
                try:
                    confirm1 = input("\n是否继续保存助记词文件? [y/N]: ").lower().strip()
                except (EOFError, KeyboardInterrupt):
                    confirm1 = "n"
                    print("N")  # 显示默认选择

                if not confirm1.startswith('y'):
                    print("❌ 用户取消操作，未保存文件")
                    return

                # 第二次确认 - 确认理解风险
                print("\n再次确认：")
                print("您确认理解保存助记词文件的安全风险，")
                print("并承诺会妥善保管这些敏感信息？")
                try:
                    confirm2 = input("请输入 'YES' 来确认: ").strip()
                except (EOFError, KeyboardInterrupt):
                    confirm2 = ""
                    print("")  # 显示空输入

                if confirm2 != "YES":
                    print("❌ 确认失败，未保存文件")
                    print("💡 提示：您可以选择仅查看助记词（不保存文件）")

                    # 提供仅显示选项
                    try:
                        show_only = input("是否仅在终端显示助记词（不保存文件）? [y/N]: ").lower().strip()
                    except (EOFError, KeyboardInterrupt):
                        show_only = "n"
                        print("N")  # 显示默认选择

                    if show_only.startswith('y'):
                        self._display_wallet_info_only(wallet_info)
                    return

                # 第三次确认 - 确认文件路径
                print(f"\n最终确认文件路径: {output_file}")
                try:
                    confirm3 = input("确认保存到此路径? [y/N]: ").lower().strip()
                except (EOFError, KeyboardInterrupt):
                    confirm3 = "y"  # 默认确认路径
                    print("Y")  # 显示默认选择

                if not confirm3.startswith('y'):
                    try:
                        new_path = input("请输入新的文件路径（或按回车取消）: ").strip()
                    except (EOFError, KeyboardInterrupt):
                        new_path = ""
                        print("")  # 显示空输入

                    if not new_path:
                        print("❌ 用户取消操作，未保存文件")
                        return
                    output_file = new_path

            # 执行保存操作
            print(f"\n🔄 正在保存到: {output_file}")

            # 生成主输出文件
            main_content = self.formatter.format_wallet_info(
                wallet_info["mnemonic"],
                wallet_info["seed_hex"],
                wallet_info["master_key_info"],
                wallet_info["addresses"],
                wallet_info["generation_params"],
                wallet_info["split_info"],
            )

            # 确保dist目录和输出目录存在
            import os

            # 确保dist目录存在
            os.makedirs("dist", exist_ok=True)

            # 确保输出文件的目录存在
            output_dir = os.path.dirname(output_file)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)

            with open(output_file, "w", encoding="utf-8") as f:
                f.write(main_content)

            print(f"✅ 主输出文件已保存: {output_file}")

            # 如果有分割信息，询问是否保存分割文件
            split_info = wallet_info.get("split_info")
            if split_info:
                try:
                    save_splits = input("是否同时保存分割文件? [y/N]: ").lower().strip()
                except (EOFError, KeyboardInterrupt):
                    save_splits = "n"
                    print("N")  # 显示默认选择

                if save_splits.startswith('y'):
                    # 传递原始助记词给分割文件保存
                    original_mnemonic = wallet_info.get("mnemonic")
                    self._save_split_files(split_info, output_file, original_mnemonic)
                else:
                    print("⚠️  分割文件未保存")

            # 保存后的安全提醒
            print(f"\n🔒 文件已保存完成！")
            print("🚨 立即安全提醒:")
            print("1. 请立即备份此文件到多个安全位置")
            print("2. 考虑从当前设备删除此文件")
            print("3. 确保备份存储在离线环境")
            print("4. 定期验证备份的完整性")

        except Exception as e:
            raise RuntimeError(f"保存输出文件失败: {str(e)}")

    def _display_wallet_info_only(self, wallet_info: Dict) -> None:
        """仅在终端显示钱包信息，不保存文件"""
        print("\n" + "=" * 60)
        print("🔐 钱包信息 - 仅显示模式")
        print("=" * 60)

        print(f"\n📝 助记词 ({len(wallet_info['mnemonic'].split())} 个单词):")
        print(f"   {wallet_info['mnemonic']}")

        print(f"\n🌱 种子 (前16字节):")
        print(f"   {wallet_info['seed_hex'][:32]}...")

        print(f"\n🔑 生成的地址:")
        for network, addresses in wallet_info['addresses'].items():
            print(f"   {network.capitalize()}:")

            # 询问用户是否要显示完整地址列表
            if len(addresses) > 3:
                try:
                    show_all = input(f"     是否显示所有 {len(addresses)} 个{network}地址? [y/N]: ").lower().startswith('y')
                except (EOFError, KeyboardInterrupt):
                    # 处理EOF错误（如管道输入）或用户中断
                    show_all = False
                    print("N")  # 显示用户选择
            else:
                show_all = True

            if show_all:
                # 显示所有地址
                for i, addr in enumerate(addresses):
                    print(f"     {i+1:2d}. {addr.address}")
            else:
                # 只显示前3个地址
                for i, addr in enumerate(addresses[:3]):
                    print(f"     {i+1:2d}. {addr.address}")
                if len(addresses) > 3:
                    print(f"     ... 还有 {len(addresses) - 3} 个地址")
                    print(f"     💡 提示: 完整地址列表可保存到文件中查看")

        # 显示分割信息
        split_info = wallet_info.get('split_info')
        if split_info:
            print(f"\n🔐 分割信息:")
            if split_info['type'] == 'card':
                print(f"   分割类型: 卡片分割 (错位分散算法)")
                print(f"   卡片数量: {len(split_info['cards'])}")
                print("   卡片预览:")
                for i, card in enumerate(split_info['cards'], 1):
                    print(f"     Card {i}: {card.display_format()}")
                    print(f"     掩码位置: {card.masked_positions}")
                    print()

            elif split_info['type'] == 'shamir':
                print(f"   分割类型: Shamir分割")
                print(f"   恢复阈值: {split_info['recovery_info']['threshold']}")
                print(f"   总分片数: {split_info['recovery_info']['total_shares']}")
                print("   分片预览:")
                for i, share in enumerate(split_info['shares'], 1):
                    print(f"     分片 {i}: {share.share_mnemonic}")
                    print()

        print(f"\n" + "=" * 60)
        print("⚠️  此信息未保存到文件")
        print("请手动安全记录您需要的信息")
        print("如需查看完整信息，建议保存到文件")
        print("=" * 60)

    def _save_split_files(self, split_info: Dict, base_filename: str, original_mnemonic: str = None) -> None:
        """保存分割相关文件"""
        base_name = os.path.splitext(base_filename)[0]

        if split_info["type"] == "card":
            # 保存卡片文件
            card_content = self.formatter.format_card_split_output(
                split_info["cards"], split_info["instructions"]
            )
            card_file = f"{base_name}_cards.md"
            with open(card_file, "w", encoding="utf-8") as f:
                f.write(card_content)
            print(f"✅ 卡片分割文件已保存: {card_file}")

        elif split_info["type"] == "shamir":
            # 为每个分片生成单独的文件，文件名格式：*_Part(N-M).md
            shares = split_info["shares"]
            recovery_info = split_info["recovery_info"]

            saved_files = []
            for share in shares:
                # 生成单个分片内容
                share_content = self.formatter.format_single_shamir_share(
                    share, recovery_info, original_mnemonic
                )
                # 文件名格式：基础名_Part(N-M).md，其中N是分片ID，M是总分片数
                share_file = f"{base_name}_Part({share.share_id}-{share.total_shares}).md"

                with open(share_file, "w", encoding="utf-8") as f:
                    f.write(share_content)
                saved_files.append(share_file)
                print(f"✅ Shamir分片 {share.share_id}/{share.total_shares} 已保存: {share_file}")

            print(f"✅ 所有 {len(shares)} 个分片文件已保存完成")
            if original_mnemonic:
                print(f"✅ 分片文件已保存，原始助记词已隐藏以提高安全性")
            print(f"📁 保存的文件: {', '.join(saved_files)}")