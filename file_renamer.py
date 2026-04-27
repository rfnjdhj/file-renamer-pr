#!/usr/bin/env python3
"""文件批量重命名工具

支持三种重命名模式：
- prefix: 给目录下所有文件添加前缀
- suffix: 给目录下所有文件添加后缀（在扩展名前）
- number: 将目录下所有文件按数字序号重命名
"""

import os
import sys
import argparse


def get_files(directory):
    """获取目录下的所有文件（不包括子目录），按字母顺序排序
    
    Args:
        directory: 目录路径
        
    Returns:
        按字母顺序排序的文件名列表
        
    Raises:
        NotADirectoryError: 目录不存在
    """
    if not os.path.isdir(directory):
        raise NotADirectoryError(f"目录不存在: {directory}")
    
    files = []
    for item in os.listdir(directory):
        item_path = os.path.join(directory, item)
        if os.path.isfile(item_path):
            files.append(item)
    
    return sorted(files)


def add_prefix(files, prefix):
    """为文件列表添加前缀
    
    Args:
        files: 文件名列表
        prefix: 前缀内容
        
    Returns:
        包含 (原文件名, 新文件名) 的元组列表
    """
    renamed_files = []
    for filename in files:
        new_filename = f"{prefix}{filename}"
        renamed_files.append((filename, new_filename))
    return renamed_files


def add_suffix(files, suffix):
    """为文件列表添加后缀（在扩展名前）
    
    Args:
        files: 文件名列表
        suffix: 后缀内容
        
    Returns:
        包含 (原文件名, 新文件名) 的元组列表
    """
    renamed_files = []
    for filename in files:
        name, ext = os.path.splitext(filename)
        new_filename = f"{name}{suffix}{ext}"
        renamed_files.append((filename, new_filename))
    return renamed_files


def add_number(files):
    """为文件列表按数字序号重命名
    
    Args:
        files: 文件名列表（已按字母顺序排序）
        
    Returns:
        包含 (原文件名, 新文件名) 的元组列表
    """
    renamed_files = []
    file_count = len(files)
    
    # 计算需要的前导零位数，最多支持 999 个文件
    if file_count <= 9:
        padding = 1
    elif file_count <= 99:
        padding = 2
    else:
        padding = 3
    
    for i, filename in enumerate(files, start=1):
        _, ext = os.path.splitext(filename)
        new_filename = f"{str(i).zfill(padding)}{ext}"
        renamed_files.append((filename, new_filename))
    
    return renamed_files


def display_preview(renamed_files):
    """显示重命名预览
    
    Args:
        renamed_files: 包含 (原文件名, 新文件名) 的元组列表
    """
    print("-" * 60)
    print(f"{'原文件名':<30} -> {'新文件名':<30}")
    print("-" * 60)
    
    for old_name, new_name in renamed_files:
        print(f"{old_name:<30} -> {new_name:<30}")
    
    print("-" * 60)
    print(f"共计 {len(renamed_files)} 个文件将被重命名")


def confirm_action():
    """询问用户确认操作
    
    Returns:
        True 如果用户确认，False 如果用户取消
    """
    while True:
        user_input = input("请确认是否执行重命名操作？(y/n): ").strip().lower()
        if user_input in ['y', 'yes']:
            return True
        elif user_input in ['n', 'no']:
            return False
        else:
            print("输入无效，请输入 y 或 n")


def get_backup_filename(directory, filename):
    """生成不冲突的备份文件名
    
    Args:
        directory: 目录路径
        filename: 原始文件名
        
    Returns:
        不冲突的备份文件名
    """
    base_name = filename
    counter = 0
    
    while True:
        if counter == 0:
            backup_name = f"{base_name}.bak"
        else:
            backup_name = f"{base_name}.bak{counter}"
        
        backup_path = os.path.join(directory, backup_name)
        if not os.path.exists(backup_path):
            return backup_name
        
        counter += 1


def perform_rename(directory, renamed_files, with_backup=False):
    """执行实际的重命名操作
    
    Args:
        directory: 文件所在目录
        renamed_files: 包含 (原文件名, 新文件名) 的元组列表
        with_backup: 是否启用冲突备份机制（仅用于 number 模式）
        
    Returns:
        成功重命名的文件数量
    """
    success_count = 0
    for old_name, new_name in renamed_files:
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)
        
        try:
            # 检查新文件名是否已存在
            if os.path.exists(new_path):
                if with_backup:
                    # number 模式：备份已存在的文件
                    backup_name = get_backup_filename(directory, new_name)
                    backup_path = os.path.join(directory, backup_name)
                    
                    # 检查是否是自己重命名为自己（避免不必要的操作）
                    if old_name == new_name:
                        print(f"跳过: '{old_name}' 重命名为自身，无需操作")
                        continue
                    
                    # 检查原文件和目标文件是同一个文件吗？
                    if os.path.samefile(old_path, new_path):
                        print(f"跳过: '{old_name}' 和目标文件是同一个文件")
                        continue
                    
                    # 备份已存在的目标文件
                    os.rename(new_path, backup_path)
                    print(f"备份冲突文件: {new_name} -> {backup_name}")
                    
                    # 现在可以安全重命名
                    os.rename(old_path, new_path)
                    print(f"重命名成功: {old_name} -> {new_name}")
                    success_count += 1
                else:
                    # prefix/suffix 模式：保持原有行为，跳过冲突
                    print(f"警告: 新文件名 '{new_name}' 已存在，跳过 '{old_name}'")
                    continue
            else:
                # 目标文件不存在，直接重命名
                os.rename(old_path, new_path)
                print(f"重命名成功: {old_name} -> {new_name}")
                success_count += 1
        except Exception as e:
            print(f"错误: 重命名 '{old_name}' 失败: {e}")
    
    return success_count


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="文件批量重命名工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python file_renamer.py prefix ./docs "2026_"        # 给 docs 目录下所有文件添加前缀 "2026_"
  python file_renamer.py suffix ./images "_backup"      # 给 images 目录下所有文件添加后缀 "_backup"
  python file_renamer.py number ./files                  # 将 files 目录下所有文件按数字序号重命名
        """
    )
    
    subparsers = parser.add_subparsers(dest="mode", help="重命名模式")
    
    # prefix 子命令
    prefix_parser = subparsers.add_parser("prefix", help="给文件添加前缀")
    prefix_parser.add_argument("directory", help="目标目录路径")
    prefix_parser.add_argument("prefix", help="要添加的前缀内容")
    
    # suffix 子命令
    suffix_parser = subparsers.add_parser("suffix", help="给文件添加后缀（在扩展名前）")
    suffix_parser.add_argument("directory", help="目标目录路径")
    suffix_parser.add_argument("suffix", help="要添加的后缀内容")
    
    # number 子命令
    number_parser = subparsers.add_parser("number", help="按数字序号重命名文件")
    number_parser.add_argument("directory", help="目标目录路径")
    
    args = parser.parse_args()
    
    # 如果没有提供子命令，显示帮助信息
    if args.mode is None:
        parser.print_help()
        sys.exit(0)
    
    try:
        # 获取目录下的文件列表
        files = get_files(args.directory)
        
        # 检查目录是否为空
        if not files:
            print(f"提示: 目录 '{args.directory}' 下没有文件")
            sys.exit(0)
        
        # 处理不同的重命名模式
        if args.mode == "prefix":
            renamed_files = add_prefix(files, args.prefix)
            print(f"模式: 添加前缀 '{args.prefix}'")
        elif args.mode == "suffix":
            renamed_files = add_suffix(files, args.suffix)
            print(f"模式: 添加后缀 '{args.suffix}'")
        elif args.mode == "number":
            # 检查文件数量是否超过 999
            if len(files) > 999:
                print(f"警告: 文件数量 ({len(files)}) 超过 999，序号将从 001 开始")
                print("提示: 建议将文件分批处理以获得更好的命名效果")
            renamed_files = add_number(files)
            print(f"模式: 数字序号重命名")
        
        # 显示预览
        print(f"目录: {args.directory}")
        display_preview(renamed_files)
        
        # 询问用户确认
        if confirm_action():
            print("\n开始执行重命名操作...")
            # number 模式启用冲突备份机制，prefix/suffix 模式保持原有行为
            with_backup = (args.mode == "number")
            success_count = perform_rename(args.directory, renamed_files, with_backup=with_backup)
            print(f"\n操作完成: 成功重命名 {success_count}/{len(renamed_files)} 个文件")
        else:
            print("操作已取消")
            sys.exit(0)
    
    except NotADirectoryError as e:
        print(f"错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"错误: 发生未预期的错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
