#!/usr/bin/env python3
"""WalletX CLI entry point"""

import sys
from cli.parser import create_argument_parser
from cli.interactive import interactive_mode, prompt_missing_params
from cli.handlers.wallet import WalletGenerator
from cli.handlers.card_split import handle_card_recovery
from cli.handlers.shamir import handle_shamir_recovery
from cli.utils.filenames import generate_default_filename


def run():
    """Main CLI entry point"""
    parser = create_argument_parser()
    args = parser.parse_args()

    # Handle special options
    if args.list_networks:
        from core.derivation import KeyDerivation
        kd = KeyDerivation(b"\x00" * 64)
        print("支持的网络:")
        for network in kd.get_supported_networks():
            print(f"  - {network}")
        return

    if args.shamir_recover:
        handle_shamir_recovery(args)
        return

    if args.card_recover:
        handle_card_recovery(args)
        return

    if args.validate:
        from core.mnemonic import MnemonicGenerator
        from utils.validation import MnemonicValidator
        validator = MnemonicValidator()
        mnemonic_gen = MnemonicGenerator()
        print(f"🔍 验证助记词：{args.validate[:50]}...")
        result = validator.comprehensive_validate(args.validate)
        print(f"基础验证结果: {'✅ 有效' if result['is_valid'] else '❌ 无效'}")

        if not result["is_valid"]:
            print("验证错误:")
            for validation_type in ["format_validation", "words_validation", "checksum_validation"]:
                if validation_type in result and "errors" in result[validation_type]:
                    for error in result[validation_type]["errors"]:
                        print(f"  - {error}")

        if result["is_valid"]:
            print(f"\n🔑 验证码功能")
            try:
                verification_code = mnemonic_gen.generate_verification_code(args.validate)
                print(f"✅ 助记词验证码: {verification_code}")
                code_info = mnemonic_gen.get_verification_code_info(verification_code)
                if code_info.get('valid_format'):
                    print(f"   格式: {code_info['format']}")
                    print(f"   说明: {code_info['description']}")
            except Exception as e:
                print(f"⚠️ 验证码生成失败: {e}")
        return

    try:
        generator = WalletGenerator()

        if args.interactive:
            params = interactive_mode()
            output_file = params.pop("output_file")
            display_only = params.pop("display_only", False)
            wallet_info = generator.generate_wallet(**params)
        else:
            need_prompt = (args.words == 24 and not args.split) or (not args.output and not args.display_only)

            if need_prompt:
                params = prompt_missing_params(args)
                wallet_info = generator.generate_wallet(
                    word_count=params["word_count"],
                    passphrase=params["passphrase"],
                    networks=params["networks"],
                    address_count=params["address_count"],
                    split_mode=params["split_mode"],
                    split_params=params["split_params"],
                    mnemonic=params.get("mnemonic"),
                )
                output_file = params["output_file"]
                display_only = params["display_only"]
            else:
                display_only = args.display_only
                split_params = {}
                if args.split == "card":
                    split_params = {"num_cards": args.card_num}
                elif args.split == "shamir":
                    split_params = {"threshold": args.shamir_threshold, "total_shares": args.shamir_total}

                wallet_info = generator.generate_wallet(
                    word_count=args.words,
                    passphrase=args.passphrase,
                    networks=args.networks,
                    address_count=args.addresses,
                    split_mode=args.split,
                    split_params=split_params,
                    mnemonic=args.mnemonic,
                )
                output_file = args.output
                if not output_file:
                    output_file = generate_default_filename(args.words, args.split, split_params)
                    print(f"📁 自动生成文件名: {output_file}")

        if display_only:
            generator._display_wallet_info_only(wallet_info)
            print("\n🎉 钱包生成完成!")
        else:
            generator.save_output(wallet_info, output_file)
            print("\n🎉 钱包生成完成!")

        print("\n⚠️  安全提示:")
        print("- 请安全保存生成的助记词信息")

    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        sys.exit(1)
